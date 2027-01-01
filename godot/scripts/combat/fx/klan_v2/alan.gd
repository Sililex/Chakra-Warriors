extends Node3D
## Klan tekniklerinin yerde kalan alanı (yalnız görünmez altyapı; görünüşü tekniğin kendisi verir). Sayaçla değil doğasıyla biter:
## güç 1'den başlar, "dogal" kadar yavaş azalır; ateş (ates_k) ve rüzgâr (ruzgar_k) hızlandırır. Oyuncu ve yapay zekâ aynı.
var yapan: WeakRef
var r := 5.0
var guc := 1.0
var dogal := 0.03          # saniyede kendi kendine azalma
var ates_k := 0.0
var ruzgar_k := 0.0
var tik := Callable()      # fn(alan, içindeki düşmanlar) her 0.4 sn
var ciz := Callable()      # fn(alan, dt) her kare
var bitti := Callable()    # fn(alan)
var ates_fn := Callable()  # fn(alan): ateş değince (yanıcı gaz)
var yas := 0.0
var _t := 0.0


static func kur(c: Node3D, at: Vector3, yaricap: float, o := {}) -> Node3D:
	var a = load("res://scripts/combat/fx/klan_v2/alan.gd").new()
	a.yapan = weakref(c)
	a.r = yaricap
	for k in o:
		a.set(k, o[k])
	c.get_tree().current_scene.add_child(a)
	a.global_position = at
	a.add_to_group("klan_alan")
	return a


## etki: "ates_k" (ateş jutsusu) ya da "ruzgar_k" (Fūton); hepsi aynı yoldan
static func etkile(at: Vector3, yaricap: float, tur: String, miktar := 0.5) -> void:
	for a in (Engine.get_main_loop() as SceneTree).get_nodes_in_group("klan_alan"):
		if a.global_position.distance_to(at) < a.r + yaricap:
			a.guc -= float(a.get(tur)) * miktar
			if tur == "ates_k" and a.ates_fn.is_valid():
				a.ates_fn.call(a)


func sahip() -> Node3D:
	var c = yapan.get_ref()
	return c if c != null and is_instance_valid(c) else null


func icinde(p: Vector3) -> bool:
	return Vector2(p.x - global_position.x, p.z - global_position.z).length() < r and absf(p.y - global_position.y) < 5.0


func _process(dt: float) -> void:
	yas += dt
	_t += dt
	guc -= dogal * dt
	if ciz.is_valid():
		ciz.call(self, dt)
	if _t >= 0.4:
		_t = 0.0
		var c := sahip()
		if c != null and tik.is_valid():
			var ic := []
			for f in get_tree().get_nodes_in_group("fighters"):
				if icinde(f.global_position) and Combat.hostile(c, f) and not f.is_dead():
					ic.append(f)
			tik.call(self, ic)
	if guc <= 0.0:
		set_process(false)
		remove_from_group("klan_alan")
		if bitti.is_valid():
			bitti.call(self)
		queue_free()
