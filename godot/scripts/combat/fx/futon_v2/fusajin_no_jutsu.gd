extends RefCounted
## Fūsajin no Jutsu v2 (Fūton rehberi kart 050, palet S): gizlenmeye yarayan yoğun yerel kum perdesi.
## Oynanış eskisiyle birebir (futon_g4.fusajin_no_jutsu): meşguliyet 0.5, merkez atanın ayağındaki zemin; 4 sn boyunca 0.25 sn'de bir
## 7 m içindeki düşmanlar hedefini kaybeder (1.0 sn) ve yavaşlar (0.6 sn). Çarpışma gövdesi yok.
## Görsel: plan/blender/futon/v2/fusajin_no_jutsu.py → data/fx_fusajin_no_jutsu.bin. Önce ayak çevresinde ani kum halkası kalkar ve 7 m'ye
## açılır; arkasından opak kum kabarmaları alanı ortası dahil boşluksuz örter (oyuncuyu izleyen delik yok), etek gerçek zemine oturur,
## kabarmalar ağır ağır kaynar; 4 sn sonunda kesik kenarla erir ve atanın o anki yerine hafif kum dökülür.

const ID := "fusajin_no_jutsu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const KUM6 := ["E9CF98", "E9CF98", "B88E5E", "B88E5E", "76543D", "76543D"]
const SURE := 4.0
const R := 7.0


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var at: Vector3 = pj.gp(c.global_position)
	if not v.is_empty():
		_perde(v, at)
	var h := {"c": c}   # döngü düğümü doğrudan tutmaz (silinirse hata yağmuru)
	pj.every(SURE, 0.25, func(_i, _k): _adim(pj, h, at), func(): _dokul(h))
	Sfx.play("wind", at, 0.7)
	Sfx.play("th_sand", at, 0.9, 0.8)


static func _adim(pj, h: Dictionary, at: Vector3) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null:
		return
	for e in pj.enemies_near(c, at, R):
		if pj.live(e):
			if e.has_method("lose_target"):
				e.lose_target(1.0)
			if e.has_method("apply_status"):
				e.apply_status("slow", 0.6)


## Görünürlük döndü: atanın o anki yerinde hafif kum dökülmesi
static func _dokul(h: Dictionary) -> void:
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if c == null or O.kamera_uzak(c.global_position) > 35.0:
		return
	var z := O.zerre(14, 0.45, Vector3.DOWN, 25.0, 0.5, 1.5, ["E9CF98", "B88E5E"])
	(z.process_material as ParticleProcessMaterial).gravity = Vector3(0, -7.0, 0)
	O.sahne().add_child(z)
	z.global_position = c.global_position + Vector3.UP * 1.9
	z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
	Sfx.play("th_sand", c.global_position, 1.3, 0.35)


## Perde: 0-0.25 sn halka kalkıp açılır, 0.1-0.5 sn kabarmalar yerden yükselip alanı örter, 3.5-4.0 sn erir
static func _perde(v: Dictionary, at: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var pe := O.mi(v, "perde", O.toz_kutle(["76543D", "B88E5E", "E9CF98"], 0.95), {"dalga": 0.14, "akis": 0.9, "salinim": 0.0})
	var ke := O.mi(v, "kenar", O.toz_kutle(["76543D", "B88E5E", "E9CF98"], 0.95), {"dalga": 0.06, "akis": 1.5, "salinim": 0.0})
	var ha := O.mi(v, "halka", O.toz_kutle(["76543D", "B88E5E", "E9CF98"], 0.95), {"dalga": 0.05, "akis": 3.0, "salinim": 0.0})
	kok.add_child(pe)
	kok.add_child(ke)
	kok.add_child(ha)
	var uzak := O.kamera_uzak(at)
	var toz: GPUParticles3D = null
	if uzak < 45.0:
		toz = O.zerre(30 if uzak < 20.0 else 12, R * 0.9, Vector3.UP, 70.0, 1.0, 3.0, ["E9CF98", "9C7650"], false)
		(toz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -1.2, 0)
		toz.lifetime = 1.4
		kok.add_child(toz)
		toz.position = Vector3.UP * 0.5
	O.surec(kok, SURE + 0.05, func(x: float):
		var hk := clampf(x / 0.25, 0.0, 1.0)
		ha.scale = Vector3(0.6 + 6.6 * hk, 1.0 + 1.5 * hk * (1.0 - hk), 0.6 + 6.6 * hk)
		ha.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.2, 0.0, 1.0))
		var yk := clampf((x - 0.1) / 0.4, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - yk, 3.0)
		var kay := 1.0 + 0.03 * sin(x * 2.3)
		pe.scale = Vector3(0.55 + 0.45 * e, maxf(0.02, e), 0.55 + 0.45 * e) * kay
		pe.rotation.y = x * 0.12
		ke.scale = Vector3(0.7 + 0.3 * e, maxf(0.02, e), 0.7 + 0.3 * e)
		var son := clampf((x - (SURE - 0.5)) / 0.5, 0.0, 1.0)
		pe.set_instance_shader_parameter("sonum", maxf(son, 1.0 - yk))
		ke.set_instance_shader_parameter("sonum", maxf(son * 1.2, 1.0 - yk))
		if toz and son > 0.0:
			toz.emitting = false)
	O.YI.ekle(at, R, O.YI.RUZGAR, SURE, Vector3.ZERO, 0.8)
