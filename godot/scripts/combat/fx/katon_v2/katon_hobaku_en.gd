extends RefCounted
## Katon: Hobaku-en v2 (Katon rehberi kart 56): ayak çevresinde kapanıp bele yükselen çift halka. Palet S (mühür).
## Oynanış eskisiyle birebir (katon_g5.hobaku_en): meşguliyet 0.6; hedef 22 m (yoksa hiçbir şey); 2.0 sn boyunca 0.08 sn adımla her 6. adımda
## hedefe hasar 0.35 (geri itme 0, hafif, yanma 1.5); hedefe "bind" 2.0 sn; "fire" sesi.
## Görsel: plan/blender/katon/v2/katon_hobaku_en.py → data/fx_katon_hobaku_en.bin. Bağlı hedefin YEREL uzayında: iki karşılıklı yay
## uçlarından birleşip ayak çevresinde kapanır (metal kilit sesi), üst halka gerilerek bele yükselir, içe bakan diller; ayakta keskin
## çizgili mühür dairesi. Bağ biterken (hedefin bağ durumu düşünce: erken kurtulma, ölüm; sabit 2 sn değil) kilit açılır, halkalar iki yana düşer.

const ID := "katon_hobaku_en"
const BOYA := {
	"halka": [Vector3(0.16, 0.004, 0.022), Vector3(1.15, 0.05, 0.018), Vector3(2.2, 0.42, 0.04), Vector3(4.4, 2.7, 0.6), {"sik": Vector2(0.7, 4.5), "kontrast": 1.7, "yirt": 0.42, "delik": 0.03, "kontur": 0.14}],
	"kilit": [Vector3(0.45, 0.02, 0.02), Vector3(1.9, 0.22, 0.03), Vector3(3, 1.2, 0.1), Vector3(5, 3.8, 1.2), {"sik": Vector2(1.5, 2.5), "kontrast": 1.0, "yirt": 0.1, "kontur": 0.08}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_k51.gd")
## eski etkin zamanlama: avuç duruşu, 0.3 sn hazırlık, 0.45 sn bırakış; kendi 60 kare/sn klibi (iki el içeri çekilir)
const PANIM := {"base": "palm", "bl": "k_katon_hobaku_en", "pre": 0.3, "post": 0.45, "kendi": true}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not tt:
		return
	var at = pj.gp(tt.global_position)
	# dolanma hedefin gövdesine göre: iri hedefte halka genişler, boyu uzar
	var gen = maxf(1.0, (float(tt.radius) + 0.35) / 0.80)
	var g := {} if v.is_empty() else _kur(pj, c, v, tt, float(gen))
	# --- oynanış (katon_g5.hobaku_en'den birebir)
	pj.every(2.0, 0.08, func(i, _k):
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0 = __ttw.get_ref()
		if i % 6 == 0 and pj.live(tt_l0):
			pj.hit(c_l0, tt_l0.global_position + Vector3.UP, tt_l0.radius + 0.3, pj.inf(c_l0, ID, 0.35, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.5})), func():
		if not g.is_empty():
			g["bitti"] = true)
	if tt.has_method("apply_status"):
		tt.apply_status("bind", 2.0)
	Sfx.play("fire", at, 0.9)


static func _kur(pj, c: Node3D, v: Dictionary, tt: Node3D, gen: float) -> Dictionary:
	var g := {"bitti": false}
	var S := _boya("halka")
	var kok := Node3D.new()
	tt.add_child(kok)
	kok.position = Vector3.ZERO
	# kilit noktası (yerel -Z) atana baksın
	var yon: Vector3 = c.global_position - tt.global_position
	yon.y = 0.0
	if yon.length() > 0.1:
		kok.look_at(tt.global_position + yon, Vector3.UP)
	kok.scale = Vector3.ONE / maxf(0.01, tt.scale.x)
	var rr := 0.8 * gen
	var boy: float = float(tt.get("height")) if tt.get("height") != null else 1.8
	var bel := boy * 0.5
	var yaylar: Array = []
	for s in 2:
		var n := Node3D.new()
		kok.add_child(n)
		var m := O.mi(v, "yay", S, {"dalga": 0.02, "salinim": 0.04, "akis": 3.0})
		n.add_child(m)
		yaylar.append([n, m, 1.0 if s == 0 else -1.0])
	var ust := Node3D.new()
	kok.add_child(ust)
	var ust_m: Array = []
	for s in 2:
		var m := O.mi(v, "ust_yay", S, {"dalga": 0.0, "salinim": 0.03, "akis": 4.0})
		m.rotation.y = 0.0 if s == 0 else PI
		ust.add_child(m)
		ust_m.append(m)
	var kl := O.mi(v, "kilit", _boya("kilit"), {"dalga": 0.0, "salinim": 0.0, "akis": 2.0, "ton_kay": 0.1})
	kok.add_child(kl)
	var dc: Decal = null
	var tx: Dictionary = v.get("t", {})
	if tx.has("muhur"):
		dc = Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx["muhur"]
		dc.texture_emission = tx["muhur"]
		dc.emission_energy = 1.2
		dc.size = Vector3(rr * 2.6, 2.0, rr * 2.6)
		dc.cull_mask = 0xFFFFF
		kok.add_child(dc)
		dc.position = Vector3(0, 0.3, 0)
	var l := O.isik(kok, 2.5, 5.0)
	if l:
		l.position = Vector3(0, bel, 0)
	Y.dongu_ses(kok, "fire", 2.1, 0.4, 1.1)   # kısa sürekli yanış
	var st := {"bag": false, "acik": -1.0, "kilit": false}
	var wt: WeakRef = weakref(tt)
	O.surec(kok, 3.0, func(x: float):
		var hd = wt.get_ref()
		var canli: bool = hd != null and pj.live(hd)
		var bagli: bool = canli and hd.has_method("has_status") and hd.has_status("bind")
		if bagli:
			st["bag"] = true
		if float(st["acik"]) < 0.0 and (not canli or g["bitti"] or (st["bag"] and not bagli and x > 0.3)):
			st["acik"] = x
			Sfx.play("clink", kok.global_position + Vector3.UP * bel, 1.25, 0.5)
		var ac := clampf((x - float(st["acik"])) / 0.4, 0.0, 1.0) if float(st["acik"]) >= 0.0 else 0.0
		# kapanış: karşılıklı iki yay açık ve geniş başlar, 0.3 sn'de uçlarından birleşir
		var kap := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		if kap >= 1.0 and not st["kilit"]:
			st["kilit"] = true
			Sfx.play("clink", kok.global_position + Vector3.UP * 0.3, 0.8, 0.7)   # metal kilit
		for e in yaylar:
			var n: Node3D = e[0]
			var m: MeshInstance3D = e[1]
			var sg: float = e[2]
			n.rotation.y = (0.0 if sg > 0.0 else PI) + sg * 1.1 * (1.0 - kap)
			var r := rr * lerpf(1.9, 1.0, kap)
			n.scale = Vector3(r, gen, r)
			# açılış: halka iki yana düşer (dışa yatar, yere iner)
			n.position = Vector3(0, 0.12 * (1.0 - ac), 0) + n.basis.x.normalized() * 0.5 * ac
			m.rotation.z = -1.2 * ac
			m.set_instance_shader_parameter("sonum", clampf((ac - 0.3) / 0.7, 0.0, 1.0))
		# üst halka: kapanıştan sonra gerilerek bele çıkar; bağlıyken titrer (gerginlik)
		var cik := smoothstep(0.2, 0.45, x)
		ust.position = Vector3(0, lerpf(0.12, bel, cik) - 0.6 * ac, 0)
		var ger := 1.0 + 0.03 * sin(x * 37.0) * (1.0 - ac)
		ust.scale = Vector3(rr * 0.82 * ger * (1.0 + 0.5 * ac), 1.0, rr * 0.82 * ger * (1.0 + 0.5 * ac))
		ust.visible = x > 0.15
		for i in ust_m.size():
			var m: MeshInstance3D = ust_m[i]
			m.rotation.z = (-1.0 if i == 0 else 1.0) * 1.0 * ac
			m.set_instance_shader_parameter("sonum", clampf((ac - 0.2) / 0.7, 0.0, 1.0))
		# kilit: uçların buluştuğu noktada (atana dönük), açılırken büyüyüp söner
		kl.visible = kap >= 0.9
		kl.position = Vector3(0, lerpf(0.12, bel, cik), -rr * 0.82 * ger)
		kl.scale = Vector3.ONE * gen * (1.0 + 0.8 * ac)
		kl.set_instance_shader_parameter("ton_kay", 0.1 + 0.5 * ac)
		kl.set_instance_shader_parameter("sonum", ac)
		if dc:
			dc.modulate = Color(1, 1, 1, clampf(kap, 0.0, 1.0) * (1.0 - ac))
		if l:
			l.light_energy = 2.5 * (1.0 - ac)
		if ac >= 1.0:
			kok.queue_free())
	return g
