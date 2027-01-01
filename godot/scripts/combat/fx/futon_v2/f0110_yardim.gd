extends RefCounted
## Fūton v2 kart 001-010 küçük yardımcıları (yalnız bu kartların dosyaları kullanır; görsel hazır efekt YOK, yalnız düzen):
## mermiyi izleyen ayrı kökte iz, yerleştirme / yönlendirme, zemin tepkisi (toz zerresi zeminin kendi rengiyle, yaprak, çimen yatışı, su halkası).

const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")


## n düğümünü sahneye koy; -Z ekseni (Blender +Y = tekniğin önü) yon'e baksın
static func koy(n: Node3D, at: Vector3, yon: Vector3) -> Node3D:
	O.sahne().add_child(n)
	n.global_position = at
	yonlendir(n, yon)
	return n


static func yonlendir(n: Node3D, yon: Vector3) -> void:
	if yon.length() < 0.001:
		return
	var y := yon.normalized()
	n.look_at(n.global_position + y, Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT)


## Gövde ve iz ayrı kökler (rehber): iz dünya uzayında mermiyi izler; mermi bitince (çarpma / ömür) son geçerli noktada kalır,
## ucundan söner. ac = açılma süresi (iz ağızdan geriye taşmasın), son = sönme süresi
static func iz_takip(pr: Node3D, iz: Node3D, ac := 0.05, son := 0.16, mi_list: Array = []) -> void:
	O.sahne().add_child(iz)
	iz.global_transform = pr.global_transform
	var st := {"bit": -1.0, "pr": weakref(pr)}
	O.surec(iz, 12.0, func(t: float):
		var p = (st["pr"] as WeakRef).get_ref()
		var canli: bool = p != null and is_instance_valid(p) and not bool(p.get("dead"))
		if canli:
			iz.global_transform = p.global_transform
		elif st["bit"] < 0.0:
			st["bit"] = t
		var y := clampf(t / ac, 0.0, 1.0) * 2.0
		var s := 0.0 if st["bit"] < 0.0 else clampf((t - st["bit"]) / son, 0.0, 1.0)
		for m in mi_list:
			if m != null and is_instance_valid(m):
				m.set_instance_shader_parameter("yuru", y)
				m.set_instance_shader_parameter("sonum", s)
		if s >= 1.0 and not iz.is_queued_for_deletion():
			iz.queue_free())


## Yere yakın mı (taban yüksekliği)
static func yerde(p: Vector3, esik: float) -> bool:
	return p.y - Game.terrain_height(p.x, p.z) < esik


## Zemin tepkisi: suysa halka; değilse zeminin kendi renginde opak toz zerresi + (ormanda) yaprak, çimen rüzgâr yönünde yatar.
## Uzakta önce toz azalır (LOD)
static func zemin(p: Vector3, r: float, yon: Vector3, adet: int, guc := 1.0, yaprak := true) -> void:
	var g := FL.floor_at(p)
	var wl := WaterWaves.surface_at(g, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), r, "quiet" if r < 1.2 else "water")
		return
	O.YI.ekle(g, r, O.YI.RUZGAR, 0.9 * guc, yon, guc)
	var uz := O.kamera_uzak(g)
	if uz > 70.0:
		return
	var n := adet if uz < 25.0 else maxi(1, adet / 3)
	var gc := FL.ground_col(g)
	var tz := O.zerre(n, r * 0.5, Vector3(0, 0.6, 0) + yon.normalized() * 0.5, 55.0, 1.5 * guc, 4.5 * guc, [gc, gc.darkened(0.3)])
	O.sahne().add_child(tz)
	tz.global_position = g + Vector3.UP * 0.12
	tz.get_tree().create_timer(1.4).timeout.connect(tz.queue_free)
	if yaprak and uz < 35.0 and FL.has_leaves(g):
		var yp := O.zerre(maxi(1, n / 2), r * 0.5, Vector3(0, 1.0, 0) + yon.normalized() * 0.6, 50.0, 2.0 * guc, 5.0 * guc, [Color("6E9A3A"), Color("A2A23C")])
		(yp.process_material as ParticleProcessMaterial).gravity = Vector3(0, -1.6, 0)
		O.sahne().add_child(yp)
		yp.global_position = g + Vector3.UP * 0.2
		yp.get_tree().create_timer(1.8).timeout.connect(yp.queue_free)


## Kırılma merceği (renk eklemez): kameraya dönen kare, yakın kamerada
static func mercek(boy: Vector2, guc := 1.0) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = boy
	m.mesh = q
	m.material_override = O.kirilma_mat()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_instance_shader_parameter("guc", guc)
	return m


## Sonra çalışan lambdalar silinmiş düğüm yakalamasın (oyunda "Lambda capture was freed" yağmuru): zayıf başvuru
static func zayif(o) -> Dictionary:
	return {"w": weakref(o) if o != null and is_instance_valid(o) else null}


static func al(h: Dictionary):
	var w = h.get("w")
	if w == null:
		return null
	var o = (w as WeakRef).get_ref()
	return o if o != null and is_instance_valid(o) else null
