extends Node
## Köy uykusu (2026-12-23): kurulmuş köyün sürekli dönen süs animasyonları (fener, bez, çark, tabela...) yalnız kameranın
## yakınındaki hücrelerde oynar; köy bütün görünme sınırlarının dışında kalınca kökü gizlenir. Çarpışma, kişiler ve etkileşim aynı.
## Kurulum bitince bir kez: KoyUyku.tak(kök). Yalnız o an döngüde oynayan oynatıcıları yönetir (kapı gibi olayla çalışanlara dokunmaz).

const HUCRE := 48.0
const YAKIN := 120.0         # bu uzaklıktaki hücrelerin animasyonu oynar
const GIZLE_PAY := 2800.0    # köyün kenarından bu kadar uzakta kök gizlenir (en uzun görünme sınırı 2600 m)

var kok: Node3D
var merkez := Vector3.ZERO
var yaricap := 0.0
var hucre := {}              # Vector2i -> [AnimationPlayer]
var acik := {}               # oynayan hücreler
var _t := 0.0


static func tak(k: Node3D, gizlenir := true) -> void:
	if k == null or not is_instance_valid(k) or not k.is_inside_tree() or k.has_node("KoyUyku"):
		return
	var u = load("res://scripts/world/koy_uyku.gd").new()
	u.name = "KoyUyku"
	u.kok = k
	k.add_child(u)
	u._topla(gizlenir)


func _topla(gizlenir: bool) -> void:
	var n := 0
	for a in kok.find_children("*", "AnimationPlayer", true, false):
		var ap := a as AnimationPlayer
		if not ap.is_playing() or not ap.has_animation(ap.current_animation) or ap.get_animation(ap.current_animation).loop_mode == Animation.LOOP_NONE:
			continue
		var p: Node = ap.get_parent()
		while p != null and not p is Node3D:
			p = p.get_parent()
		if p == null:
			continue
		var at: Vector3 = (p as Node3D).global_position
		var h := Vector2i(floori(at.x / HUCRE), floori(at.z / HUCRE))
		if not hucre.has(h):
			hucre[h] = []
		hucre[h].append(ap)
		ap.active = false
		n += 1
	if gizlenir:
		var ab := AABB()
		var ilk := true
		for c in kok.get_children():
			if c is Node3D:
				var q := AABB((c as Node3D).global_position, Vector3.ZERO)
				ab = q if ilk else ab.merge(q)
				ilk = false
		if not ilk:
			merkez = ab.get_center()
			yaricap = Vector2(ab.size.x, ab.size.z).length() * 0.5
	print("KOY UYKU %s: %d animasyon, %d hücre, yarıçap %.0f" % [kok.name, n, hucre.size(), yaricap])


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.4
	var cam := get_viewport().get_camera_3d()
	if cam == null or not is_instance_valid(kok):
		return
	var p := cam.global_position
	# oda içindeyken pencere manzarası köyü ayrı kameradan çizer: gizlenmez
	var odada: bool = Interiors.inst != null and Interiors.inst.inside != ""
	if yaricap > 0.0:
		var gor: bool = odada or Vector2(p.x - merkez.x, p.z - merkez.z).length() < yaricap + GIZLE_PAY
		if kok.visible != gor:
			kok.visible = gor
	var yeni := {}
	if kok.visible and not odada:
		var r := ceili(YAKIN / HUCRE)
		var c := Vector2i(floori(p.x / HUCRE), floori(p.z / HUCRE))
		for x in range(-r, r + 1):
			for z in range(-r, r + 1):
				var h := c + Vector2i(x, z)
				if hucre.has(h):
					yeni[h] = true
	for h in acik:
		if not yeni.has(h):
			_ayarla(h, false)
	for h in yeni:
		if not acik.has(h):
			_ayarla(h, true)
	acik = yeni


func _ayarla(h: Vector2i, on: bool) -> void:
	for ap in hucre[h]:
		if is_instance_valid(ap):   # yıkılan yapının oynatıcısı silinmiş olabilir
			ap.active = on
