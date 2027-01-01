extends RefCounted
## Doton v2 kart 041-048 küçük yardımcıları: yalnız yerleştirme, zemine oturtma, yer izi (Decal) ve savrulan kırıntı hareketi.
## Görünen her şekil tekniğin KENDİ modelinden (data/fx_<id>.bin) gelir; burada hazır efekt yok.

const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


## Taban oturtma (rehber kural 4): merkez + dört köşe sorgusu; eğimde en alçak köşeye iner (gömülü etek boşluğu kapatır).
## Köprü / kat farkı (1.2 m'den büyük) alt araziye indirmez.
static func taban(p: Vector3, r: float) -> float:
	var y := Game.jutsu_floor_at(p).y
	var mn := y
	for k in 4:
		var a := k * TAU / 4.0 + 0.785
		var q := Game.jutsu_floor_at(p + Vector3(cos(a), 0, sin(a)) * r)
		if absf(q.y - y) < 1.2:
			mn = minf(mn, q.y)
	return mn


## Yer izi dokusu (tekniğin kendi dokusu; Decal engebeli zemine / taşa kendiliğinden oturur). omur sonunda solup silinir.
static func iz(v: Dictionary, ad: String, p: Vector3, boyut: Vector2, donus: float, omur: float, solma := 0.6, guc := 1.0) -> Decal:
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get(ad)
	dc.size = Vector3(boyut.x, maxf(1.3, maxf(boyut.x, boyut.y) * 0.15), boyut.y)   # büyük izde eğim payı
	dc.cull_mask = 1 | 2   # zemin + yapılar (karakterlerin bacağına boyanmaz)
	dc.modulate = Color(1, 1, 1, guc)
	dc.upper_fade = 0.3
	dc.lower_fade = 0.15
	O.sahne().add_child(dc)
	dc.global_position = p + Vector3.UP * 0.1
	dc.rotation.y = donus
	var tw := dc.create_tween()
	tw.tween_interval(omur)
	tw.tween_property(dc, "modulate:a", 0.0, solma)
	tw.tween_callback(dc.queue_free)
	return dc


## Savrulan kırıntı (kendi meshi): balistik uçuş, ayrı eksende döner, yere değince oturur, ömrün son %40'ında çözülür.
## Fizik gövdesi yok (rehber: dekoratif parçaya bağımsız fizik açma). Her karede ilerler (60+ FPS).
static func savur(v: Dictionary, ad: String, mat: Material, p: Vector3, hiz: Vector3, olcek: float, omur := 1.1, yer_y = null) -> void:
	var m := O.mi(v, ad, mat, {}, false)
	if m.mesh == null:
		return
	O.sahne().add_child(m)
	m.global_position = p
	m.scale = Vector3.ONE * olcek
	m.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
	var eks := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized()
	var d := {"v": hiz, "t": 0.0, "dur": false, "zy": float(yer_y) if yer_y != null else Game.jutsu_floor_at(p).y, "w": randf_range(5.0, 12.0)}
	O.surec(m, omur, func(t: float):
		var dt: float = t - float(d["t"])
		d["t"] = t
		if not d["dur"]:
			d["v"] += Vector3(0, -20.0, 0) * dt
			m.global_position += (d["v"] as Vector3) * dt
			m.rotate(eks, float(d["w"]) * dt)
			if m.global_position.y < float(d["zy"]) + 0.05 * olcek and (d["v"] as Vector3).y < 0.0:
				m.global_position.y = float(d["zy"]) + 0.05 * olcek
				d["dur"] = true
		m.set_instance_shader_parameter("sonum", clampf((t - omur * 0.6) / (omur * 0.4), 0.0, 1.0)))


## Kemik ekinin altına metre ölçekli kök (içe aktarılan iskeletin küresel ölçeği sökülür)
static func kemik_kok(ba: Node3D) -> Node3D:
	var root := Node3D.new()
	ba.add_child(root)
	var p = ba.get_parent()
	if p is Node3D:
		var sc: Vector3 = (p as Node3D).global_basis.get_scale()
		var k := (sc.x + sc.y + sc.z) / 3.0
		if k > 0.0001:
			root.scale = Vector3.ONE / k
	return root


## Kemiğin dünya konumu (iskelet varsa), yoksa yedek
static func kemik_yer(c: Node3D, kemik: String, yedek: Vector3) -> Vector3:
	var m = c.get("model")
	if m and is_instance_valid(m) and m.get("skel") and m.skel.find_bone(kemik) >= 0:
		return (m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone(kemik))).origin
	return yedek


## Geri taşan yumuşatma (TRANS_BACK EASE_OUT eşi)
static func geri(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	var c1 := 1.70158
	return 1.0 + (c1 + 1.0) * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)


static func yumusak(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)


## Hedef gerçekten bağlı mı (bağ bitti / öldü → şekil kalkar). Durum tutmayan kukla vb. için yalnız süre geçerli.
## Sonradan çalışan lambdalar silinebilen düğümü (hedef, geçici mesh) doğrudan yakalamaz: kutuya koyup geçerliyken alınır
## (silinmiş düğüm yakalaması her çağrıda hata basıyordu).
static func tut(n) -> Dictionary:
	return {"n": n}


static func al(h: Dictionary):
	var n = h.get("n")
	if n == null or not is_instance_valid(n):
		return null
	return n


static func bagli(pj, tt) -> bool:
	if tt == null or not is_instance_valid(tt) or not pj.live(tt):
		return false
	if tt.get("statuses") is Dictionary and tt.has_method("has_status"):
		return tt.has_status("bind")
	return true


## Opak iki tonlu toz zerresi (ortak.toz) sahneye konur, ömrü bitince silinir. Uzakta azalır (rehber: önce ince toz).
static func toz(p: Vector3, adet: int, r: float, yon: Vector3, ac: float, v0: float, v1: float, renk := ["C9A57E", "7A5A45"], omur := 0.9) -> void:
	var u := O.kamera_uzak(p)
	if u > 60.0:
		return
	if u > 25.0:
		adet = maxi(2, adet / 3)
	var z := O.toz(adet, r, yon, ac, v0, v1, renk, true, omur)
	O.sahne().add_child(z)
	z.global_position = p
	z.get_tree().create_timer(omur + 0.6).timeout.connect(z.queue_free)
