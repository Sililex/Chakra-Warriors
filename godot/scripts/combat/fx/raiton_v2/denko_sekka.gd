extends RefCounted
## Denkō Sekka v2 (Raiton rehberi kart 080, palet A): çıkış noktasında ayaklar arası ince kıvılcım köprüsü → atılış yolunda zemini izleyen,
## bölümlere ayrılmış alçak hat (bölümler dünya konumunda sabit; yapan durunca ona doğru geri çekilmez) → çarpılan rakibin yanındaki bölüm
## yükselir ve rakibe kısa yay atar → süre bitince yol geriden (çıkış ucundan) silinir; varışta kısa çatal. Giriş ve çıkış ayrı köklerde.
## Görsel: plan/blender/raiton/v2/denko_sekka.py → data/fx_denko_sekka.bin
## Oynanış eskisiyle birebir (raiton_g4.denko_sekka): meşguliyet 0.3, menzil 18, varış hedefin 1.5 m önü (yoksa 14 m ileri, zemine), anında
## yer değiştirme; yolun ortasından L/2 + 1.5 m içindeki her rakibe hasar 0.8 (geri itme 4, ağır, felç 0.6).

const ID := "denko_sekka"
const R := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RENK := Color(0.55, 0.8, 1.0)
const BOL := 1.5   # bölüm boyu (m)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := R.yukle(ID)
	pj.busy(c, 0.3)
	var tt = pj.tg(c, t, 18.0)
	var a: Vector3 = c.global_position
	var b: Vector3 = pj.gp((tt.global_position - (tt.global_position - a).normalized() * 1.5) if tt else a + c.face_dir() * 14.0)
	var yol: Array = []
	if not v.is_empty():
		_kopru(v, a)
		yol = _yol(pj, v, a, b)
	c.global_position = b
	if not v.is_empty():
		_varis(v, b, a)
	for e in pj.enemies_near(c, a.lerp(b, 0.5), a.distance_to(b) * 0.5 + 1.5):
		if pj.live(e):
			var vurulan: Array = pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, ID, 0.8, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.6}))
			if not vurulan.is_empty() and not yol.is_empty():
				_yuksel(v, yol, e)
	Sfx.play("chidori", b, 1.6, 0.5)


## Çıkış: ayaklar arası köprü (0.2 sn), atılış yönüne dik
static func _kopru(v: Dictionary, a: Vector3) -> void:
	var m := R.mi(v, "kopru", R.simsek("A", 1.6), {"yuru": 0.0, "titre": 0.01, "sik": 30.0})
	R.sahne().add_child(m)
	m.global_position = Game.jutsu_floor_at(a) + Vector3.UP * 0.02
	m.rotation.y = randf() * TAU
	R.surec(m, 0.25, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.15, 0.0, 1.0)))
	Sfx.play("whoosh", a, 1.4, 0.6)


## Yol: zemini izleyen bölümler (0.5 m yükseklikte); 0.1 sn'de çıkıştan varışa dizilir, 0.9 sn'den sonra çıkış ucundan silinir.
## Döndürür: [[bölüm, orta nokta], ...]
static func _yol(pj, v: Dictionary, a: Vector3, b: Vector3) -> Array:
	var L := a.distance_to(b)
	var n := maxi(1, int(ceil(L / BOL)))
	var A := R.simsek("A", 1.5)
	var noktalar: Array = []
	for i in n + 1:
		noktalar.append(Game.jutsu_floor_at(a.lerp(b, float(i) / n)) + Vector3.UP * 0.5)
	var out: Array = []
	var kok := Node3D.new()
	R.sahne().add_child(kok)
	kok.global_position = a
	var uzak := R.kamera_uzak(a.lerp(b, 0.5))
	for i in n:
		var p: Vector3 = noktalar[i]
		var q: Vector3 = noktalar[i + 1]
		if p.distance_to(q) < 0.05:
			continue
		var m := R.mi(v, "parca%d" % (i % 3), A, {"yuru": 0.0, "titre": 0.03, "sik": 22.0 if uzak < 30.0 else 10.0})
		kok.add_child(m)
		m.global_position = p
		m.look_at(q, Vector3.UP if absf((q - p).normalized().y) < 0.97 else Vector3.RIGHT)
		m.scale = Vector3(1.0, 1.0, p.distance_to(q) / BOL)
		out.append([m, (p + q) * 0.5, float(i) / n])
	var l := R.isik(kok, 2.0, 6.0, RENK)
	if l:
		l.global_position = a.lerp(b, 0.5) + Vector3.UP
	var parcalar := out.duplicate()
	R.surec(kok, 1.5, func(x: float):
		for e in parcalar:
			var m = e[0]
			if not is_instance_valid(m):
				continue
			var s0: float = float(e[2])
			m.set_instance_shader_parameter("yuru", clampf((x - s0 * 0.1) / 0.03, 0.0, 1.0) * 1.05)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.9 - s0 * 0.45) / 0.15, 0.0, 1.0))
		if l:
			l.light_energy = 2.0 * (1.0 - clampf((x - 0.2) / 0.8, 0.0, 1.0)))
	return out


## Temas: rakibe en yakın bölüm 0.4 m yükselir, kısa yaylar ve rakibe tek bağ (yalnız o bölüm)
static func _yuksel(v: Dictionary, yol: Array, e: Node3D) -> void:
	var p: Vector3 = e.global_position + Vector3.UP
	var en: Array = yol[0]
	for s in yol:
		if (s[1] as Vector3).distance_to(p) < (en[1] as Vector3).distance_to(p):
			en = s
	var m = en[0]
	if not is_instance_valid(m):
		return
	var h := {"m": m, "y0": (m as Node3D).global_position.y}
	var sc := R.mi(v, "sicra", R.simsek("A", 1.8), {"yuru": 0.0, "titre": 0.03, "sik": 28.0})
	m.add_child(sc)
	R.surec(sc, 0.35, func(x: float):
		var mm = h["m"]
		if is_instance_valid(mm):
			var u := sin(clampf(x / 0.3, 0.0, 1.0) * PI)
			mm.global_position.y = float(h["y0"]) + 0.4 * u
		sc.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 1.0) * 1.05)
		sc.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.2, 0.0, 1.0)))
	Sfx.play("zap", p, randf_range(1.2, 1.5), 0.5)


## Varış: ayağın önünde kısa çatal (geriye ve yanlara), 0.3 sn
static func _varis(v: Dictionary, b: Vector3, a: Vector3) -> void:
	var d := b - a
	d.y = 0.0
	d = d.normalized() if d.length() > 0.05 else Vector3.FORWARD
	var m := R.mi(v, "varis", R.simsek("A", 1.7), {"yuru": 0.0, "titre": 0.02, "sik": 26.0})
	R.sahne().add_child(m)
	m.global_position = b + Vector3.UP * 0.9
	m.look_at(m.global_position + d, Vector3.UP)
	R.surec(m, 0.32, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.04, 0.0, 1.0) * 1.05)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.22, 0.0, 1.0)))
	if R.kamera_uzak(b) < 30.0:
		var k := R.kivilcim(6, 0.3, Vector3.UP - d, 70.0, 2.0, 5.0, ["CBF9FF", "4FAFFF"])
		R.sahne().add_child(k)
		k.global_position = b + Vector3.UP * 0.2
		k.get_tree().create_timer(0.5).timeout.connect(k.queue_free)
