extends RefCounted
## Sunaarashi no Jutsu v2 (Fūton rehberi 068, palet S): geniş alanı aşındıran sabit kum fırtınası.
## Oynanış eskisiyle birebir (FutonFXC.suna_arashi_no_jutsu): meşguliyet 0.8, menzil 26; merkez hedefin yeri (yoksa 12 m önde, yerde);
## 5 sn boyunca 0.25 sn'de bir: yönü dönen rüzgâr saç / kumaşı savurur; 9 m içindeki düşmanlar yavaşlar (0.6) ve hedefini kaybeder (0.5),
## her ikinci darbede vuruş 0.1 (savurma 0.5, hafif).
## Görsel: plan/blender/futon/v2/suna_arashi_no_jutsu.py → data/fx_suna_arashi_no_jutsu.bin. Önce alan çevresinde her biri kendi zemin
## yüksekliğine oturan parçalı yoğunluk sınırı kurulur, üstten kum çöker; uzun yatay tanecik bantları farklı hızlarda geçer; içerideki
## her kişinin çevresinde ayrı kişisel perde (alan etkisinden ayrı), aşınma darbelerinde hedefte küçük çizikler. Bitişte önce kişisel
## perdeler, sonra ortam kumu incelir. Hız veren Kazahana sürümünün kişisel izi kullanılmaz.

const ID := "suna_arashi_no_jutsu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const SURE := 5.0
const KUM := ["E9CF98", "B88E5E"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var st := {"perde": {}, "t0": Time.get_ticks_msec() / 1000.0}
	if not v.is_empty():
		_sinir(v, at)
		_cokus(at)
	var h := {"c": c}   # geç çalışan işlevler silinebilen düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.every(SURE, 0.25, func(i, _k):
		var d := Vector3(cos(i * 0.4), 0, sin(i * 0.4))
		var hy := randf_range(0.5, 3.0)
		Dangle.gust(at + Vector3.UP * hy, d * 28.0, 10.8, 0.7)   # yoldaki saç/kumaş savrulur (eski hamlenin oyun etkisi)
		if not v.is_empty():
			_bantlar(v, at, d, hy, i)
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		for e in pj.enemies_near(cc, at, 9.0):
			if pj.live(e):
				if e.has_method("apply_status"):
					e.apply_status("slow", 0.6)
				if e.has_method("lose_target"):
					e.lose_target(0.5)
				if not v.is_empty():
					_perde(v, e, st)
				if i % 2 == 0:
					pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.1, {"knock": 0.5, "kind": "light", "element": "fuuton"}))
					if not v.is_empty():
						_cizik(v, e.global_position + Vector3.UP * randf_range(0.7, 1.6)), Callable())
	Sfx.play("wind", at, 0.6)
	for k in 4:   # sürekli kuru sürtünme
		pj.after(k * 1.25, func():
			Sfx.play("th_sand", at, 0.8 + 0.1 * k, 0.5))


## Parçalı yoğunluk sınırı: 12 parça, her biri kendi zemin yüksekliğinde; 0-0.4 sn kurulur, bitişte ortam kumuyla incelir
static func _sinir(v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var S := O.akim("S")
	for k in 12:
		if uzak > 60.0 and k % 2 == 1:
			continue
		var a := k * TAU / 12.0 + randf_range(-0.08, 0.08)
		var dis := Vector3(cos(a), 0.0, sin(a))
		var p: Vector3 = at + dis * 9.0
		p.y = FutonLib.floor_at(p).y
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.global_position = p
		kok.look_at(p + dis, Vector3.UP)
		var m := O.mi(v, "sinir_parca", S, {"yuru": 0.0, "akis": 3.0 + randf() * 2.0, "bosluk": 0.35, "salinim": 0.1})
		kok.add_child(m)
		var gec := k * 0.03
		O.surec(kok, SURE + 1.0, func(x: float):
			m.set_instance_shader_parameter("yuru", clampf((x - gec) / 0.4, 0.0, 1.0) * 2.0)
			m.set_instance_shader_parameter("sonum", clampf((x - SURE - 0.35) / 0.6, 0.0, 1.0)))


## Başta kum alanın üstünden çöker, tabanda yassı toz yayılır
static func _cokus(at: Vector3) -> void:
	O.YI.ekle(at, 9.0, O.YI.RUZGAR, 2.0, Vector3.ZERO, 1.0)
	var uzak := O.kamera_uzak(at)
	if uzak > 70.0:
		return
	var z := O.zerre(50 if uzak < 30.0 else 20, 7.0, Vector3.DOWN, 10.0, 4.0, 8.0, KUM)
	(z.process_material as ParticleProcessMaterial).gravity = Vector3(0, -12.0, 0)
	z.lifetime = 1.3
	O.sahne().add_child(z)
	z.global_position = at + Vector3.UP * 9.0
	z.get_tree().create_timer(1.8).timeout.connect(z.queue_free)
	var yc := FutonLib.ground_col(at)
	var t2 := O.zerre(24 if uzak < 30.0 else 10, 5.0, Vector3.UP, 80.0, 1.0, 3.0, [yc.to_html(false), "B88E5E"])
	(t2.process_material as ParticleProcessMaterial).radial_velocity_min = 3.0
	(t2.process_material as ParticleProcessMaterial).radial_velocity_max = 6.0
	t2.lifetime = 1.4
	O.sahne().add_child(t2)
	t2.global_position = at + Vector3.UP * 0.3
	t2.get_tree().create_timer(2.0).timeout.connect(t2.queue_free)


## Her darbe: rüzgâr yönünde alanı baştan başa geçen iki uzun tanecik bandı, farklı hızlarla (1 sn)
static func _bantlar(v: Dictionary, at: Vector3, d: Vector3, hy: float, i: int) -> void:
	var uzak := O.kamera_uzak(at)
	var n := 2 if uzak < 50.0 else 1
	var yan := d.cross(Vector3.UP).normalized()
	for k in n:
		var lat := randf_range(-5.0, 5.0)
		var y := hy * (0.4 + k * 0.5)
		var hiz := randf_range(5.0, 12.0)
		var p0: Vector3 = at + yan * lat - d * 3.0
		p0.y = FutonLib.floor_at(p0).y + y
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		kok.global_position = p0
		kok.look_at(p0 + d, Vector3.UP)
		var m := O.mi(v, "bant%d" % ((i + k) % 3), O.akim("S"), {"yuru": 0.0, "akis": hiz * 0.6, "bosluk": 0.45, "salinim": 0.15})
		kok.add_child(m)
		O.surec(kok, 1.0, func(x: float):
			kok.global_position = p0 + d * hiz * x
			m.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 1.0) * 2.0)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.4, 0.0, 1.0)))
	if i % 4 == 0:
		O.YI.ekle(at, 9.0, O.YI.RUZGAR, 1.2, d, 1.0)


## Kişisel görüş perdesi: içerideki kişinin çevresinde dönen iki kum şeridi; alanda görüldükçe tazelenir,
## alandan çıkınca ya da süre bitince (ortam kumundan önce) incelir
static func _perde(v: Dictionary, e: Node3D, st: Dictionary) -> void:
	var simdi := Time.get_ticks_msec() / 1000.0
	var key := e.get_instance_id()
	var pd: Dictionary = st["perde"]
	if pd.has(key):
		pd[key]["son"] = simdi
		return
	var kok := Node3D.new()
	e.add_child(kok)
	var m := O.mi(v, "perde", O.akim("S"), {"yuru": 0.0, "akis": 5.0, "bosluk": 0.4, "salinim": 0.06})
	kok.add_child(m)
	var kayit := {"son": simdi}
	pd[key] = kayit
	var kalan := maxf(0.3, SURE - (simdi - float(st["t0"])))
	var son := [0.0]
	O.surec(kok, kalan + 0.3, func(x: float):
		var dt := maxf(0.0, x - float(son[0]))
		son[0] = x
		kok.rotation.y += 6.0 * dt
		m.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 1.0) * 2.0)
		var kopuk := Time.get_ticks_msec() / 1000.0 - float(kayit["son"]) > 0.5   # alandan çıktı
		var bit := clampf((x - kalan) / 0.3, 0.0, 1.0)
		m.set_instance_shader_parameter("sonum", 1.0 if kopuk else bit)
		if kopuk:
			pd.erase(key)
			kok.queue_free())


## Aşınma darbesi: hedefte kısa kesik çizikler (0.25 sn)
static func _cizik(v: Dictionary, p: Vector3) -> void:
	if O.kamera_uzak(p) > 35.0:
		return
	var m := O.mi(v, "cizik", O.akim("S"), {"yuru": 0.0, "akis": 0.0, "bosluk": 0.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation = Vector3(randf_range(-0.4, 0.4), randf() * TAU, randf_range(-0.4, 0.4))
	O.surec(m, 0.25, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.05, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.15, 0.0, 1.0)))
