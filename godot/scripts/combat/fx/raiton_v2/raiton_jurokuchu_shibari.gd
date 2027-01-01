extends RefCounted
## Raiton: Jūrokuchū Shibari v2 (Raiton rehberi kart 085, palet G): on altı dikme arasında sık elektrik ağı.
## Oynanış eskisiyle birebir (raiton_g11.jurokuchu_shibari): meşguliyet 0.9, hedef 24 m (yoksa önde 10 m); açık kafes dünyada kayıtlı
## (yarıçap 4.5, 3 sn; Katon: Suyaki bu kafesi fırına çevirir); 3 sn boyunca 0.12 sn aralık, her 4. adımda 4.6 m içindekiler bağlanır
## (bind 0.6) ve çarpılır (0.2, itme 0, sersem 0.5).
## Görsel: plan/blender/raiton/v2/raiton_jurokuchu_shibari.py → data/fx_raiton_jurokuchu_shibari.bin. 4.5 m çemberde 16 dar taş kaide
## yerden yükselir, üst noktaları sırayla yüklenir; komşu dikmeler arasına çapraz teller örülür (kameraya göre arka yarı soluk);
## bağlama darbesi hedefe en yakın panellerde dolaşır; kafes yanıyorsa (Suyaki) aynı ağ ısı rengine döner (ikinci çember yok);
## 3 sn sonunda üst ağ söner, sütunlar çekilir.

const ID := "raiton_jurokuchu_shibari"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const DO := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TAS := ["A39C92", "6B655F", "36322F"]
const ISI := ["7A2410", "FF7A2A", "FFE9B8"]   # Suyaki fırını: ağın ısı rengi
const RY := 4.5


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var gor := {"kok": null, "fl": []}
	if not v.is_empty():
		gor["kok"] = _kafes(v, at, gor)
	# kanon: Katon: Suyaki bu kafesi fırına çevirir — açık kafesler dünyada kayıtlı
	var cages: Array = Engine.get_meta("jurokuchu_cages", [])
	cages = cages.filter(func(x): return float(x["until"]) > Time.get_ticks_msec() / 1000.0)
	cages.append({"at": at, "r": 4.5, "until": Time.get_ticks_msec() / 1000.0 + 3.0})
	Engine.set_meta("jurokuchu_cages", cages)
	R.isik(at + Vector3.UP * 2.0, 5.0, 10.0, 0.6)
	var cw: WeakRef = weakref(c)
	pj.every(3.0, 0.12, func(i, _k):
		var cc = cw.get_ref()
		if cc == null or i % 4 != 0:
			return
		for e in pj.enemies_near(cc, at, 4.6):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("bind", 0.6)
				_nabiz(gor, at, e.global_position)
				pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton", "stun": 0.5})), Callable())
	Sfx.play("chidori", at, 0.8)


## Kafes: 16 kaide + dikme + panel. Zaman: 0-0.25 kaideler yükselir (sırayla), dikme tepeleri sırayla yüklenir; 0.25'ten ağ örülür;
## 3.0-3.4 ağ söner, sütunlar çekilir
static func _kafes(v: Dictionary, at: Vector3, gor: Dictionary) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var uzak := O.kamera_uzak(at)
	var tmat := O.govde(TAS)
	var kaide := []
	var dikme := []
	var ag := []
	var fl: Array = gor["fl"]
	for i in 16:
		var th := i * TAU / 16.0
		var yer := Basis(Vector3.UP, th) * Vector3(RY, 0, 0)
		var gy := Game.terrain_height(at.x + yer.x, at.z + yer.z)
		var p := Vector3(yer.x, gy - at.y, yer.z)
		var kd := DO.mi(v, "kaide", tmat, {}, uzak < 25.0)
		kok.add_child(kd)
		kd.position = p + Vector3.DOWN * 1.0
		kd.rotation.y = randf() * TAU
		kaide.append([kd, p])
		var dk := R.kanal(v, "dikme", "G", {"titre": 0.03, "sik": 22.0, "yuru": 0.0})
		kok.add_child(dk)
		dk.position = p
		dikme.append(dk)
		var pn := R.kanal(v, "ag", "G", {"titre": 0.04, "sik": 20.0, "yuru": 0.0})
		kok.add_child(pn)
		pn.position = Vector3(0, p.y, 0)
		pn.rotation.y = th
		ag.append(pn)
		fl.append(0.0)
	var isi := {"on": false}
	O.surec(kok, 3.4, func(x: float):
		var cam: Camera3D = kok.get_viewport().get_camera_3d() if kok.is_inside_tree() else null
		var gb: Vector3 = (cam.global_position - at) if cam else Vector3.FORWARD
		gb.y = 0.0
		var dt := 1.0 / maxf(30.0, Engine.get_frames_per_second())
		var cek := clampf((x - 3.0) / 0.4, 0.0, 1.0)
		# Suyaki fırını: aynı ağ ısı rengine döner
		if not isi["on"] and fmod(x, 0.25) < dt and GroundFX.kind_at(at) == "burning":
			isi["on"] = true
			for pn in ag:
				(pn as MeshInstance3D).material_override = O.simsek(ISI, 1.7)
		for i in 16:
			var gec := i * 0.012
			var u := clampf((x - gec) / 0.18, 0.0, 1.0)
			var kd: MeshInstance3D = kaide[i][0]
			var p: Vector3 = kaide[i][1]
			kd.position = p + Vector3.DOWN * (1.0 - (1.0 - pow(1.0 - u, 3.0))) - Vector3.UP * cek * 1.0
			kd.set_instance_shader_parameter("sonum", cek)
			var dk: MeshInstance3D = dikme[i]
			dk.set_instance_shader_parameter("yuru", clampf((x - 0.1 - gec) / 0.15, 0.0, 1.0) * 1.05)
			dk.position = p + Vector3.DOWN * cek * 1.0
			dk.set_instance_shader_parameter("sonum", clampf((x - 3.1) / 0.3, 0.0, 1.0))
			var pn: MeshInstance3D = ag[i]
			var orta := Basis(Vector3.UP, (i + 0.5) * TAU / 16.0) * Vector3(1, 0, 0)
			var arka := orta.dot(gb) < 0.0
			fl[i] = maxf(0.0, float(fl[i]) - dt)
			pn.set_instance_shader_parameter("yuru", clampf((x - 0.25 - i * 0.01) / 0.12, 0.0, 1.0) * 1.05)
			pn.set_instance_shader_parameter("guc", (0.35 if arka else 0.85) + float(fl[i]) * 2.4)
			pn.set_instance_shader_parameter("sonum", clampf((x - 2.95) / 0.25, 0.0, 1.0)))
	R.iz(v, "iz", at, 9.8, 10.0)
	Sfx.play("rai_eda_topla", at, 0.6, 0.5)   # ince ağ titreşimi
	return kok


## Bağlama darbesi: hedefe en yakın iki panel kısa parlar (darbe yakın bağlarda dolaşır)
static func _nabiz(gor: Dictionary, at: Vector3, e: Vector3) -> void:
	if not is_instance_valid(gor["kok"]):
		return
	var fl: Array = gor["fl"]
	if fl.size() < 16:
		return
	var d := e - at
	var th := fposmod(atan2(-d.z, d.x), TAU)   # Basis(UP, th) * X yönünün açısı
	var i := int(th / (TAU / 16.0)) % 16
	fl[i] = 0.25
	fl[(i + 15) % 16] = maxf(float(fl[(i + 15) % 16]), 0.15)
	fl[(i + 1) % 16] = maxf(float(fl[(i + 1) % 16]), 0.15)
	R.kivilcim(e + Vector3.UP, 4, Vector3.UP)
