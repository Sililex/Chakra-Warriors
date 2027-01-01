extends RefCounted
## Katon v2 kart 16-22 küçük yardımcıları (teknik değil: kayıt bu adla bir jutsu bulmaz). Yalnız yerleştirme / çevre sorgusu;
## görünen şekiller her tekniğin kendi meshinden (data/fx_<id>.bin), renk tekniğin kendi paletinden.

const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")


static func zemin(p: Vector3) -> float:
	return Game.terrain_height(p.x, p.z)


## Su yüzeyi yüksekliği (yoksa NAN)
static func su(p: Vector3, r := 1.8) -> float:
	return WaterWaves.surface_at(p, r)


## Tekniğin kendi iz dokusu: yere bakan decal; omur sonra 2 sn'de solar
static func iz(tex: Texture2D, at: Vector3, en: float, boy: float, omur: float, yon := Vector3.ZERO) -> Decal:
	if tex == null:
		return null
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tex
	dc.size = Vector3(en, 2.0, boy)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = Vector3(at.x, zemin(at) + 0.4, at.z)
	if yon.length() > 0.01:
		dc.rotation.y = atan2(-yon.x, -yon.z)
	else:
		dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(omur)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	return dc


## Köz / kıvılcım / zerre: ortak köz parçacığı, tekniğin kendi renkleriyle (açık → koyu)
static func zerre(adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, renk: Array, tek := false, cizgi := true, yercekimi := 2.2) -> GPUParticles3D:
	var k := O.kor(adet, yaricap, yon, ac, v0, v1, tek, cizgi)
	var pm := k.process_material as ParticleProcessMaterial
	if not renk.is_empty():
		var gr := Gradient.new()
		var off := PackedFloat32Array()
		var cs := PackedColorArray()
		for i in renk.size():
			off.append(float(i) / maxf(1.0, renk.size() - 1.0))
			cs.append(Color(renk[i]))
		gr.offsets = off
		gr.colors = cs
		var gt := GradientTexture1D.new()
		gt.gradient = gr
		pm.color_ramp = gt
	pm.gravity = Vector3(0, yercekimi, 0)
	return k


## Sahneye tek seferlik zerre: sure sonra silinir
static func zerre_at(at: Vector3, adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, renk: Array, yercekimi := -6.0, cizgi := true, sure := 1.2) -> GPUParticles3D:
	var k := zerre(adet, yaricap, yon, ac, v0, v1, renk, true, cizgi, yercekimi)
	O.sahne().add_child(k)
	k.global_position = at
	k.get_tree().create_timer(sure).timeout.connect(k.queue_free)
	return k


## Isı kırılması dörtgeni (renk eklemez); guc instance uniform
static func isi(boy: Vector2) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = boy
	m.mesh = q
	m.material_override = O.isi_mat()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


## Mesh örneğini kökü belli bir noktada olacak şekilde pivotla: menteşe (model uzayında) etrafında dönsün diye
static func pivotla(mi: MeshInstance3D, mentese: Vector3) -> Node3D:
	var pv := Node3D.new()
	pv.position = mentese
	mi.position = -mentese
	pv.add_child(mi)
	return pv


## Döngülü ses (gövdeye bağlı): iptalde kısa geçişle kısılır
static func dongu_ses(at: Node3D, ad: String, pitch: float, vol: float) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick(ad)
	a.unit_size = 6.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * vol))
	a.pitch_scale = pitch
	a.autoplay = true
	at.add_child(a)
	return a


static func sus(a: AudioStreamPlayer3D, sure := 0.25) -> void:
	if a == null or not is_instance_valid(a) or a.has_meta("sus"):
		return
	a.set_meta("sus", true)   # her kare çağrılsa da tek geçiş
	var tw := a.create_tween()
	tw.tween_property(a, "volume_db", -40.0, sure)
	tw.tween_callback(a.stop)
