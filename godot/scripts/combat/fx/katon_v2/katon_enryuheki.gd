extends RefCounted
## Katon: Enryūheki v2 (Katon rehberi kart 55): kıvrılmış ejderin gövdesinden örülen savunma duvarı.
## Oynanış eskisiyle birebir (katon_g4.enryuheki): meşguliyet 0.8; merkez atanın 3 m önü (yer); 4.0 sn boyunca saniyede 30 kez:
## merkezin 5.5 m içindeki düşmanlara "yanma" 0.6 sn; merkezin 1.8 m üstüne 5 m'den yakın başkasının mermisi eritilir (patlama izi 0.5); "fire" sesi.
## Görsel: plan/blender/katon/v2/katon_enryuheki.py → data/fx_katon_enryuheki.bin. Ejder başı atanın arkasından (çemberin başı) çıkıp
## 5.2 m yarıçaplı çemberi bir kez dolanır, geçtiği yerde gövde dilimleri yükselir: sırt dikenleri üst sınır, kıvrık karın alt sınır, aralardan
## karşı taraf görünür; baş turu bitince kuyruğun üstünde durur (iki uç net). Mermi erirken yalnız temas pulları beyazlaşır (buhar sesi).
## Bitişte kuyruktan başa doğru çözülür.

const ID := "katon_enryuheki"
const BOYA := {
	"govde": [Vector3(0.17, 0.008, 0.03), Vector3(1.25, 0.13, 0.018), Vector3(2.5, 0.85, 0.04), Vector3(4.8, 3.5, 0.9), {"sik": Vector2(1.6, 3), "kontrast": 1.9, "yirt": 0.42, "delik": 0.04, "kontur": 0.15}],
	"pul": [Vector3(0.9, 0.1, 0.02), Vector3(2.4, 0.7, 0.03), Vector3(3.6, 2.3, 0.25), Vector3(6, 5, 2), {"sik": Vector2(1.5, 3), "kontrast": 1.0, "yirt": 0.25, "kontur": 0.06}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_k51.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (kendi 60 kare/sn klibi: ellerle ön hattı çizer), 0.6 sn bırakış
const PANIM := {"base": "breath", "bl": "k_katon_enryuheki", "pre": 0.7, "post": 0.6, "kendi": true}
const R := 5.2
const SUR := 4.0
const DILIM := PI / 3.0


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var center = pj.gp(c.global_position + d * 3.0)
	var a0 = atan2(-d.x, -d.z) + PI       # çember kullanıcının arkasından başlar
	var g := {} if v.is_empty() else _kur(pj, v, center, float(a0))
	# --- oynanış (katon_g4.enryuheki'den birebir)
	pj.every(SUR, 1.0 / 30.0, func(_i, _k):
		var c_l0: Node3D = __cw.get_ref()
		for e in pj.enemies_near(c_l0, center, 5.5):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("burn", 0.6)
		for pr in c_l0.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr.get("shooter") != c_l0 and pr.global_position.distance_to(center + Vector3.UP * 1.8) < 5.0:
				if not g.is_empty():
					_eritme(v, pr.global_position, center)
				LazyFx.g("KatonFXB")._blast_marks(pr.global_position, 0.5)
				pr.queue_free(), func():
		if not g.is_empty():
			g["bitti"] = true)
	Sfx.play("fire", center, 0.7)


## Gövde ekseninin yüksekliği (Blender betiğindeki govde_h ile aynı): dilim başına iki dalga
static func _h(delta: float) -> float:
	return 1.55 + 0.55 * sin(fposmod(delta, DILIM) / DILIM * TAU * 2.0)


static func _kur(pj, v: Dictionary, center: Vector3, a0: float) -> Dictionary:
	var F := _boya("govde")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = center
	var uzak := O.kamera_uzak(center)
	var dilimler: Array = []
	for k in 6:
		var am := a0 - (k + 0.5) * DILIM
		var yy: float = pj.gp(center + Vector3(-sin(am), 0, -cos(am)) * R).y
		var n := Node3D.new()
		kok.add_child(n)
		n.position = Vector3(0, yy - center.y - 0.15, 0)
		n.rotation.y = a0 - k * DILIM
		var m := O.mi(v, "govde%d" % (k % 2), F, {"dalga": 0.06, "salinim": 0.1, "akis": 2.6})
		n.add_child(m)
		n.scale = Vector3(1, 0.01, 1)
		n.visible = false
		dilimler.append([n, m])
	var kn := Node3D.new()
	kok.add_child(kn)
	kn.position = Vector3(0, (dilimler[0][0] as Node3D).position.y, 0)
	kn.rotation.y = a0
	var kuy := O.mi(v, "kuyruk", F, {"dalga": 0.05, "salinim": 0.14, "akis": 3.0})
	kn.add_child(kuy)
	kn.visible = false
	var bas := Node3D.new()
	var __basw = O.zb(bas)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.sahne().add_child(bas)
	var bm := O.mi(v, "kafa", F, {"dalga": 0.05, "salinim": 0.08, "akis": 3.0, "ton_kay": 0.05})
	bas.add_child(bm)
	bas.global_position = center + Vector3(-sin(a0), 0, -cos(a0)) * R + Vector3.UP * 0.6
	var hl := O.isik(bas, 3.5, 11.0)
	if hl:
		hl.position = Vector3(0, 0.5, 0)
	var ml := O.isik(kok, 5.0, 16.0)
	if ml:
		ml.position = Vector3.UP * 2.0
	if uzak < 50.0:
		var kr := O.kor(24, 0.7, Vector3(0, 0.5, 1), 60.0, 1.0, 4.0)
		bas.add_child(kr)
	Y.iz(v, "iz", center, R * 2.36, 7.0)
	Y.dongu_ses(kok, "fire", SUR, 0.45, 0.7)
	Sfx.play("roar", center, 0.6, 0.55)   # alçak kükreme
	var g := {"bitti": false}
	var T1 := TAU * R / 30.0   # bir tur (eski hız: 30 m/sn)
	var yer0: float = (dilimler[0][0] as Node3D).position.y
	O.surec(kok, SUR + 0.25, func(x: float):
		var bas_l0 = __basw.get_ref()
		var delta := minf(x * 30.0 / R, TAU)
		# dilimler: baş geçerken yükselir; bitişte kuyruktan başa doğru çözülür
		for k in 6:
			var n: Node3D = dilimler[k][0]
			var m: MeshInstance3D = dilimler[k][1]
			var bas_t := k * DILIM * R / 30.0
			if x >= bas_t:
				n.visible = true
				var s := smoothstep(0.0, 0.28, x - bas_t)
				n.scale = Vector3(1, maxf(0.01, s), 1)
			m.set_instance_shader_parameter("sonum", clampf((x - (3.3 + k * 0.1)) / 0.3, 0.0, 1.0))
		kn.visible = true
		kn.scale = Vector3(1, maxf(0.01, smoothstep(0.0, 0.25, x)), 1)
		kuy.set_instance_shader_parameter("sonum", clampf((x - 3.15) / 0.3, 0.0, 1.0))
		# baş: tur boyunca gövdenin dalgasını izler; tur bitince kuyruğun üstünde, biraz yukarıda durur
		if is_instance_valid(bas_l0):
			var a := a0 - delta
			var y := yer0 + _h(delta) + 0.25 + (0.75 * smoothstep(T1, T1 + 0.4, x))
			var p := center + Vector3(-sin(a), 0, -cos(a)) * R
			p.y = center.y + y + 0.08 * sin(x * 3.0)
			var ileri := Vector3(cos(a), 0, -sin(a))   # a azalırken teğet
			var dh := 0.55 * cos(fposmod(delta, DILIM) / DILIM * TAU * 2.0) * TAU * 2.0 / DILIM / R if x < T1 else 0.0
			bas_l0.global_position = p
			bas_l0.look_at(p + ileri + Vector3.UP * clampf(dh, -0.8, 0.8), Vector3.UP)
			bm.scale = Vector3.ONE * (1.0 + 0.04 * sin(x * 7.0))
			bm.set_instance_shader_parameter("sonum", clampf((x - 3.85) / 0.3, 0.0, 1.0))
			if x > SUR + 0.2:
				bas_l0.queue_free())
	return g


## Mermi erir: temas noktasında yalnız pullar beyazlaşır, kısa buhar sesi ve kıvılcım
static func _eritme(v: Dictionary, p: Vector3, center: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p
	var dis := Vector3(p.x - center.x, 0, p.z - center.z)
	if dis.length() > 0.1:
		n.look_at(p + dis, Vector3.UP)
	var m := O.mi(v, "pul", _boya("pul"), {"ton_kay": 0.9, "dalga": 0.02, "salinim": 0.0})
	n.add_child(m)
	O.surec(n, 0.35, func(x: float):
		var u := x / 0.35
		m.scale = Vector3.ONE * (1.0 + 0.3 * u)
		m.set_instance_shader_parameter("ton_kay", 0.9 * (1.0 - u))
		m.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))
	if O.kamera_uzak(p) < 35.0:
		var k := O.kor(8, 0.15, Vector3.UP, 120.0, 2.0, 6.0, true, true)
		O.sahne().add_child(k)
		k.global_position = p
		k.get_tree().create_timer(0.9).timeout.connect(k.queue_free)
	Sfx.play("th_steam", p, 1.2, 0.5)
