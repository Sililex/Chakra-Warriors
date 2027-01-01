extends RefCounted
## Mugen Tsukuyomi (Sonsuz Ay Okuyucu) — kanon: On Kuyruk jinchūrikisi (Madara / Kaguya) Rinne Sharingan'ı aya yansıtır;
## ayın ışığına bakan herkes sonsuz rüyaya düşer, Tanrı Ağacı'nın kökleri (Shinju) onları kozaya sarar. Rinnegan sahibi
## ve gözü ayın ışığından korunan etkilenmez. Oyunda: On Kuyruk jinchūrikisi + Rinnegan şart; 400 m çevredeki düşmanlar
## uzun süre rüyada (bağlı, chakrası emilir), kozaya sarılır. Görünen her şey bu dosyada sıfırdan üretilir:
## kızıl ay + yüzeyinde dönen halkalar ve dokuz tomoe, gökten inen ışık sütunu, yerden yükselip spiral sarılan kök lifleri.

const RANGE := 400.0
const DUR := 24.0


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	if c == Game.player and not (bool(Game.profile.get("jubi_jinchuriki", false)) and Progress.has_eye("rinnegan")):
		Hud.msg("Mugen Tsukuyomi için On Kuyruk jinchūrikisi ve Rinnegan gerekli.", Color(1.0, 0.6, 0.5))
		return
	pj.busy(c, 2.0)
	var B = LazyFx.g("IntonV2B")
	var moon: Node3D = B.ay(pj, c.global_position, DUR)
	B.cepheler(pj, c.global_position)
	# kızıl gök: ekran tonu yükselir, rüya boyunca kalır, sonra söner
	var tw := moon.create_tween()
	tw.tween_method(func(a): WorldJubi._tint(a), 0.0, 0.55, 1.4)
	tw.tween_interval(DUR - 3.0)
	tw.tween_method(func(a): WorldJubi._tint(a), 0.55, 0.0, 1.6)
	tw.tween_callback(func(): WorldJubi._tint(0.0))
	pj.shake(0.8)
	Sfx.play("chakra", c.global_position, 0.35)
	pj.after(1.4, func():
		if not pj.live(c):
			return
		var n := 0
		for e in pj.enemies_near(c, c.global_position, RANGE):
			if not is_instance_valid(e) or e.is_dead():
				continue
			if e.get_meta("eyes", {}).get("kind", 0) == 3 or (e.has_method("has_eye") and e.has_eye("rinnegan")):
				continue   # kanon: Rinnegan sahibi rüyaya düşmez
			n += 1
			if e.has_method("apply_status"):
				e.set_meta("mugen_hold", true)   # kanon: rüya süresince tutar (ortak kitleme sınırından muaf)
				e.apply_status("bind", DUR)
				var we: WeakRef = weakref(e)
				e.get_tree().create_timer(DUR).timeout.connect(func():
					var x = we.get_ref()
					if x != null and is_instance_valid(x):
						x.remove_meta("mugen_hold"))
			if e.get("chakra") != null:
				e.set("chakra", maxf(0.0, float(e.get("chakra")) - 40.0))   # saf genjutsu: hasar yok, rüyada chakrası emilir
			Combat.popup_text(e.global_position + Vector3.UP * 2.6, "Sonsuz rüya!", Color(1.0, 0.45, 0.4))
			B.koza(pj, e, DUR)
		Hud.banner("MUGEN TSUKUYOMI", "Ay kızıl bir gözle parladı: çevrendeki %d kişi sonsuz rüyaya düştü." % n, Color(0.95, 0.35, 0.3)))
