extends RefCounted
## Fūton: Fūjin no Ya v2 (Fūton rehberi kart 040, palet B): üç uzun delici hava oku.
## Oynanış eskisiyle birebir (futon_g9.kazahana_fujin_ya): meşguliyet 0.6, sol elde yay 0.8 sn, 0.6 sn boyunca 0.2 sn arayla üç ok:
## nişan yönünde elden, hız 60, delici, ömür 1.0, hasar 0.45, savurma 7 (ağır); yol boyunca saç / kumaş savrulması.
## Görsel: plan/blender/futon/v2/kazahana_fujin_ya.py → data/fx_kazahana_fujin_ya.bin.
## Hazırlık (salınımdan önceki 0.3 sn): yayın önünde kısa bir çizgide üç kama uç sırayla kurulur.
## Ok: ince düz gövde + çift düzlemli baş + iki açık kuyruk (gövde mermide). Arkasında havayı sıkıştırdığı dar kanal dünyada kalır
## (ayrı kök; isabette silinmez, ok yolunu bitirince söner). Her geçilen hedefte küçük halka; ok durmaz.

const ID := "kazahana_fujin_ya"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tut := {"c": c}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	for k in 3:
		pj.after(maxf(0.0, rt - 0.3 + k * 0.08), func():
			if not is_instance_valid(tut["c"]) or not pj.live(tut["c"]):
				return
			var cc = tut["c"]
			var u := O.mi(v, "uc", O.akim("B"), {"yuru": 0.0, "akis": 0.0, "bosluk": 0.0})
			O.sahne().add_child(u)
			var bit := 0.3 - k * 0.08 + 0.05
			O.surec(u, bit, func(x: float):
				if not is_instance_valid(tut["c"]):
					return
				var c2 = tut["c"]
				var d: Vector3 = c2.face_dir()
				u.global_position = Jutsu._hand(c2) + d * (0.35 + k * 0.28)
				u.global_basis = Basis.looking_at(d, Vector3.UP)
				u.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 2.0)
				u.set_instance_shader_parameter("sonum", clampf((x - (bit - 0.05)) / 0.05, 0.0, 1.0)))
			Sfx.play("swing_blade", cc.global_position, 1.8 + k * 0.1, 0.25))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	_tut(c, "yumi", 0.8, "Left")
	var tut := {"c": c, "t": t}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	pj.every(0.6, 0.2, func(_i, _k):
		if not is_instance_valid(tut["c"]):
			return
		var cc = tut["c"]
		var hd: Node3D = tut["t"] if is_instance_valid(tut["t"]) else null
		var d = Jutsu._aim(cc, hd)
		var from = Jutsu._hand(cc)
		Dangle.gust(from + d * 13.0, d * 28.0, 15.6, 0.7)
		var holder := Node3D.new()
		if not v.is_empty():
			var ok := O.mi(v, "ok", O.akim("B"), {"yuru": 2.0, "akis": 10.0, "bosluk": 0.0})
			ok.position.z = 0.8
			holder.add_child(ok)
			var ky := O.mi(v, "kuyruk", O.akim("B"), {"yuru": 2.0, "akis": 8.0, "bosluk": 0.15, "salinim": 0.03})
			ky.position.z = 0.8
			holder.add_child(ky)
		var pr = pj.shot(cc, from, d, 60.0, holder, pj.inf(cc, ID, 0.45, {"knock": 7.0, "kind": "heavy", "element": "fuuton"}), null, true, 1.0, func(p, _h):
			if not v.is_empty():
				_halka(v, p, d, 1.0))
		if not v.is_empty():
			_kanal(v, pr, from, d)
			_halka(v, from + d * 0.3, d, 0.35)
		Sfx.play("wind", cc.global_position, 2.0, 0.6)
		Sfx.play("whoosh", from, 2.2, 0.5), Callable())


## Dar kanal: atış noktasından okun o anki yerine uzanan ince hat; ok bitince (ya da yolun sonunda) 0.4 sn'de uçtan söner
static func _kanal(v: Dictionary, pr: Node3D, from: Vector3, d: Vector3) -> void:
	var k := O.mi(v, "kanal", O.akim("B"), {"yuru": 2.0, "akis": -6.0, "bosluk": 0.35})
	O.sahne().add_child(k)
	k.global_position = from
	var b := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	var st := {"pr": pr, "uz": 0.1, "bit": -1.0}
	O.surec(k, 1.5, func(x: float):
		if float(st["bit"]) < 0.0:
			if is_instance_valid(st["pr"]) and not bool((st["pr"] as Node3D).get("dead")):
				st["uz"] = maxf(0.1, ((st["pr"] as Node3D).global_position - from).length() - 0.4)
			else:
				st["bit"] = x
		k.global_basis = b * Basis.from_scale(Vector3(1.0, 1.0, float(st["uz"])))
		var sn := 0.0
		if float(st["bit"]) >= 0.0:
			sn = clampf((x - float(st["bit"])) / 0.4, 0.0, 1.0)
		k.set_instance_shader_parameter("sonum", sn))


## Küçük halka: oka dik, 0.22 sn'de açılıp söner (ok durmaz)
static func _halka(v: Dictionary, p: Vector3, d: Vector3, s: float) -> void:
	var h := O.mi(v, "halka", O.akim("B"), {"yuru": 2.0, "akis": 4.0, "bosluk": 0.3})
	O.sahne().add_child(h)
	h.global_position = p
	var b := Basis.looking_at(d, Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	O.surec(h, 0.22, func(x: float):
		var u := x / 0.22
		h.global_basis = b.scaled(Vector3.ONE * s * lerpf(0.2, 0.9, 1.0 - (1.0 - u) * (1.0 - u)))
		h.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
	if s >= 1.0:
		Sfx.play("hit_blade", p, 1.5, 0.45)
