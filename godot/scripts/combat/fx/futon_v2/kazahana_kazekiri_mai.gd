extends RefCounted
## Fūton: Kazekiri no Mai v2 (Fūton rehberi kart 038, palet B): dört çevresel kesiş dalgası.
## Oynanış eskisiyle birebir (futon_g9.kazahana_kazekiri_mai): meşguliyet 1.0; 1 sn boyunca 0.25 sn arayla dört dalga, her dalgada
## model çeyrek tur döner ve dalga başına 0.4 rad kaymış 8 yönde delici mermi (hız 24, ömür 0.5, hasar 0.1, savurma 4, hafif), mermi dönüşü 22.
## Görsel: plan/blender/futon/v2/kazahana_kazekiri_mai.py → data/fx_kazahana_kazekiri_mai.bin.
## Her dalga: 8 kısa dönen bıçak (dalgaya göre farklı yükseklikte) + bıçaklarla birlikte açılan, arası açık sektörlü kesik halka;
## önceki dalganın halkası silinirken yenisi belirir → üst kamerada dört dalga ayrı sayılır. Sekizli iç döngü tek dalga olarak sahnelenir.

const ID := "kazahana_kazekiri_mai"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const YUK := [0.0, 0.35, -0.25, 0.6]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tut := {"c": c}   # gecikmeli lambdalar düğümü doğrudan yakalamaz (silinmiş yakalama hatası)
	pj.every(1.0, 0.25, func(i, _k):
		if not is_instance_valid(tut["c"]) or not pj.live(tut["c"]):
			return
		var cc = tut["c"]
		if cc.get("model"):
			cc.model.rotation.y += PI * 0.5
		if not v.is_empty():
			_etek(v, cc.global_position + Vector3.UP * (1.1 + YUK[i % 4]), i)
		for k in 8:
			var d = Vector3(cos(k * TAU / 8.0 + i * 0.4), 0, sin(k * TAU / 8.0 + i * 0.4))
			var holder := Node3D.new()
			holder.name = "h"
			var b: MeshInstance3D = null
			if not v.is_empty():
				b = O.mi(v, "bicak", O.akim("B"), {"yuru": 0.0, "akis": 7.0, "bosluk": 0.05})
				b.name = "b"
				b.position.y = YUK[i % 4]
				holder.add_child(b)
			var pr = pj.shot(cc, cc.global_position + Vector3.UP * 1.1 + d * 0.8, d, 24.0, holder, pj.inf(cc, ID, 0.1, {"knock": 4.0, "kind": "light", "element": "fuuton"}), null, true, 0.5)
			pr.spin = Vector3(0, 22, 0)
			if b:
				var st := {"y": 0.0}
				pr.on_tick = func(p, dt: float) -> void:
					st["y"] = float(st["y"]) + dt
					var bb := p.get_node_or_null("h/b") as MeshInstance3D
					if bb:
						var y: float = st["y"]
						bb.set_instance_shader_parameter("yuru", clampf(y / 0.05, 0.0, 1.0) * 2.0)
						bb.set_instance_shader_parameter("sonum", clampf((y - 0.36) / 0.14, 0.0, 1.0))
		Sfx.play("wind", cc.global_position, 1.6, 0.6)
		Sfx.play("swing_blade", cc.global_position, 1.1 + 0.08 * i, 0.5), Callable())


## Dalga halkası: bıçaklarla aynı hızda açılır (0.8 + 24 t), bıçak yönlerine hizalı; bir sonraki dalga gelirken uçtan silinir
static func _etek(v: Dictionary, p: Vector3, i: int) -> void:
	var e := O.mi(v, "etek", O.akim("B"), {"yuru": 2.0, "akis": 3.0, "bosluk": 0.1})
	O.sahne().add_child(e)
	e.global_position = p
	e.rotation.y = -i * 0.4
	O.surec(e, 0.5, func(x: float):
		var r := 0.8 + 24.0 * x
		e.scale = Vector3(r, 1.0 + 0.5 * x, r)
		e.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.28, 0.0, 1.0)))
