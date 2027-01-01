class_name LoadingScreen
extends Control
## Yükleme ekranı (sumi-e). Referans: interfaceingame.com yükleme ekranları (Sekiro, Witcher 3, God of War, Assassin's Creed,
## Death Stranding) ortak düzeni: atmosferik sahne arka planı, sol altta başlık + çizgi + açıklamalı ipucu (dönerek değişir),
## sağ altta dönen küçük simge + aşama yazısı + ince ilerleme, logo geri planda.
## Bizim dilde: gölgelendiriciyle çizilen mürekkep dağ katmanları + kırmızı güneş + kayan sis, ensō dönen simge,
## ilerleme kırmızı fırça darbesi olarak uzar. main.gd "L" (Label) ve "B" (ProgressBar) adlarıyla günceller.

const BG_SHADER := """shader_type canvas_item;
uniform vec4 ink : source_color = vec4(0.045, 0.04, 0.036, 1.0);
uniform vec4 sun_col : source_color = vec4(0.8, 0.16, 0.11, 1.0);
uniform vec2 res = vec2(1920.0, 1080.0);

float hash(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) { float v = 0.0; float a = 0.5; for (int i = 0; i < 5; i++) { v += a * noise(p); p *= 2.03; a *= 0.5; } return v; }
// sırt profili: keskin tepeli (ridged) gürültü
float ridge(float x, float seed) {
	float v = 0.0; float a = 0.5; float f = 1.0;
	for (int i = 0; i < 5; i++) { float n = noise(vec2(x * f + seed, seed * 1.7)); n = 1.0 - abs(n * 2.0 - 1.0); v += a * n * n; f *= 2.1; a *= 0.48; }
	return v;
}

void fragment() {
	vec2 uv = UV;
	float asp = res.x / res.y;
	vec2 p = vec2(uv.x * asp, uv.y);
	// gök: koyu washi tonu, ufka doğru açılır
	vec3 col = mix(vec3(0.085, 0.078, 0.072), vec3(0.2, 0.188, 0.175), smoothstep(0.0, 0.7, uv.y));
	col *= 0.85 + 0.25 * fbm(p * 1.6 + vec2(TIME * 0.01, 0.0));
	// kırmızı güneş (mürekkep kâğıdına basılmış gibi kenarı hafif tırtıklı) + yumuşak hale
	vec2 sc = vec2(0.71 * asp, 0.3);
	float sd = length(p - sc) + (noise(p * 90.0) - 0.5) * 0.002;
	float sun = 1.0 - smoothstep(0.104, 0.108, sd);
	col = mix(col, sun_col.rgb * (0.78 + 0.1 * fbm(p * 12.0)), sun * 0.92);
	col += sun_col.rgb * 0.07 * exp(-max(sd - 0.1, 0.0) * 7.0);
	// dağ katmanları: uzak (açık, sisli) -> yakın (koyu mürekkep); çok yavaş paralaks
	for (int i = 0; i < 4; i++) {
		float fi = float(i);
		float base = 0.5 + fi * 0.115;
		float amp = 0.3 - fi * 0.045;
		float freq = 1.0 + fi * 0.6;
		float x = p.x * freq + fi * 13.7 + TIME * 0.006 * (fi + 1.0);
		float h = base - ridge(x, fi * 7.3) * amp;
		h += (noise(vec2(p.x * 70.0, fi * 3.0)) - 0.5) * 0.004;   // fırça kenarı
		float inside = smoothstep(h - 0.0015, h + 0.0015, uv.y);
		float dep = uv.y - h;
		// mürekkep yoğunluğu: sırtta koyu, eteğe doğru sise karışır (yakın katman daha dolu)
		float dens = mix(exp(-dep * (10.0 - fi * 2.0)), 1.0, fi * 0.2);
		vec3 lc = mix(ink.rgb, vec3(0.3, 0.285, 0.27), mix(0.6, 0.0, fi / 3.0));
		float tex = 0.84 + 0.16 * fbm(vec2(p.x * 9.0, uv.y * 45.0) + fi);   // kuru fırça lifleri
		col = mix(col, lc * tex, inside * clamp(dens, 0.0, 1.0) * (0.72 + fi * 0.09));
		// katmanlar arası kayan sis
		float mist = smoothstep(0.0, 0.1, dep) * (1.0 - smoothstep(0.1, 0.28, dep));
		float fog = fbm(vec2(p.x * 1.4 - TIME * 0.025 * (fi + 1.0), uv.y * 3.0 + fi));
		col = mix(col, vec3(0.24, 0.23, 0.215), inside * mist * fog * 0.4);
	}
	// kâğıt dokusu, vinyet, alt kısım yazılar için koyu
	col += (hash(floor(FRAGCOORD.xy * 0.7)) - 0.5) * 0.02;
	vec2 q = uv - 0.5;
	col *= 1.0 - smoothstep(0.35, 0.95, length(q * vec2(1.1, 1.3))) * 0.7;
	col *= 1.0 - smoothstep(0.55, 1.0, uv.y) * 0.6;
	COLOR = vec4(col, 1.0);
}
"""

static var _shader: Shader

var _tip_i := 0
var _tip_box: VBoxContainer
var _bar: ProgressBar
var _stroke: Control
var _spin: TextureRect
var _photo: TextureRect
var _kb := 0.0
var _scroll: Control


func _fit_photo() -> void:
	if _photo:
		_photo.size = size * 1.12
		_photo.position = -size * 0.06


## Oyunun gerçek mekanikleri (tuş adları oyuncunun atamasından)
static func tips() -> Array:
	var k = func(a: String) -> String: return Keys.name(a) if Keys.binds.has(a) else a
	return [
		["Kawarimi", "%s ile darbe gelmeden yerine kütük bırakıp kaçarsın. Sol üstteki kütükler kalan hakkını gösterir. Genjutsu'ya düştüğünde aynı tuş Kai olur." % k.call("substitute")],
		["Chakra kontrolü", "Chakran kendiliğinden dolar; hızını chakra kontrolün belirler. Jutsu attıkça ve %s ile meditasyon yaptıkça gelişir." % k.call("charge")],
		["Çağrı tuşu", "Bir hayvanla sözleşmen varsa %s ile yanına çağırırsın; aynı tuş onu geri gönderir. %s ile emir verirsin." % [k.call("summon"), k.call("summon_cmd")]],
		["Uzun atlayış", "%s tuşuna kısa basınca işaretli yere atlarsın. Basılı tutarsan işaret uzaklaşır, bırakınca oraya sıçrarsın; hız ustalığın arttıkça daha uzağa gidersin." % k.call("leap")],
		["Duvar atılımı", "Duvardayken %s ile chakra harcayıp atılırsın. Duvar ve ağaç tırmanmak chakra kontrolünü geliştirir." % k.call("leap")],
		["Ustalık", "Yaptıkça gelişirsin: yumrukla vurdukça taijutsu, silahla vurdukça kenjutsu ilerler. Antrenman kuklasına vurmak iki kat sayılır."],
		["Klan teknikleri", "Klanının gizli teknikleri Güç'ün arttıkça kendiliğinden öğrenilir. Doğana uymayan teknikler, o doğayı ikinci doğa olarak alınca açılır."],
		["Görev masası", "Köyündeki görev masasından görev alırsın. Takip ettiğin hedefi %s ile değiştirebilirsin; ok ve ışık sütunu yolu gösterir." % k.call("track_next")],
		["Bingo Kitabı", "Kaçak ninjaların başında ödül var. Bingo Kitabı'ndan birini takibe alıp avlayabilirsin."],
		["Hızlı seyahat", "Haritadan keşfettiğin köylere, bölgelere ve yerlere ışınlanabilirsin."],
		["Ninja koşusu", "%s ile ninja koşusuna geçersin; havadayken aynı tuş seni ileri atar." % k.call("dash")],
	]


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	process_mode = Node.PROCESS_MODE_ALWAYS
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if _shader == null:
		_shader = Shader.new()
		_shader.code = Game.sh(BG_SHADER)
	# 2026-12-15: siyah-kırmızı mürekkep dağ (samuray) arka planı kaldırıldı (kullanıcı: "hiçbir yerde görmek istemiyorum");
	# taban sıcak akşam rengi, üstüne Konoha çekimi
	var bg = ColorRect.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.36, 0.27, 0.19)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	# 2026-12-15 Naruto teması: arka plan yeni Blender Konoha'dan çekimler (assets/ui_bl/load/*.jpg), yavaş kayan
	# (Ken Burns) görüntü; yoksa eski mürekkep dağları kalır
	var shots: Array = []
	var dir := "res://assets/ui_bl/load/"
	for f in ResourceLoader.list_directory(dir) if DirAccess.dir_exists_absolute(dir) else PackedStringArray():
		if f.ends_with(".jpg") or f.ends_with(".png"):
			shots.append(dir + f)
	if not shots.is_empty():
		_photo = TextureRect.new()
		_photo.texture = load(shots.pick_random())
		_photo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_photo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		_photo.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_photo)
		resized.connect(_fit_photo)
		var shade := TextureRect.new()   # alt + sol karartma: yazılar okunsun
		var gt := GradientTexture2D.new()
		var gr := Gradient.new()
		gr.offsets = PackedFloat32Array([0.0, 0.55, 1.0])
		gr.colors = PackedColorArray([Color(0.04, 0.03, 0.02, 0.0), Color(0.04, 0.03, 0.02, 0.15), Color(0.04, 0.03, 0.02, 0.85)])
		gt.gradient = gr
		gt.fill_from = Vector2(0.5, 0.0)
		gt.fill_to = Vector2(0.5, 1.0)
		shade.texture = gt
		shade.set_anchors_preset(Control.PRESET_FULL_RECT)
		shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		shade.stretch_mode = TextureRect.STRETCH_SCALE
		shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(shade)
	# logo: sol üst
	var logo = LazyFx.g("UI").vbox(0)
	logo.position = Vector2(96, 80)
	add_child(logo)
	if ResourceLoader.exists("res://assets/ui_bl/hitai_plate.png"):
		var hp := TextureRect.new()
		hp.texture = load("res://assets/ui_bl/hitai_plate.png")
		hp.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		hp.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
		hp.custom_minimum_size = Vector2(170, 68)
		hp.mouse_filter = Control.MOUSE_FILTER_IGNORE
		logo.add_child(hp)
	var t = LazyFx.g("UI").label("CHAKRA WARRIORS", 58, LazyFx.g("UI").CREAM, HORIZONTAL_ALIGNMENT_LEFT, true)
	t.add_theme_font_override("font", LazyFx.g("UI").title_font())
	logo.add_child(t)
	logo.add_child(LazyFx.g("UI").brush_line(220, Color(0.95, 0.5, 0.12)))
	# ipucu: sol alt
	# ipucu açık bir parşömende: krem kâğıt + iki yanda Blender'da çizilmiş sopa (Kurbağa sözleşmesi gibi)
	_scroll = PanelContainer.new()
	var paper := StyleBoxFlat.new()
	paper.bg_color = Color(0.93, 0.87, 0.74)
	paper.content_margin_left = 44; paper.content_margin_right = 44; paper.content_margin_top = 22; paper.content_margin_bottom = 24
	paper.shadow_color = Color(0, 0, 0, 0.45)
	paper.shadow_size = 10
	paper.shadow_offset = Vector2(4, 6)
	_scroll.add_theme_stylebox_override("panel", paper)
	_scroll.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_scroll.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_scroll.offset_left = 110; _scroll.offset_bottom = -84; _scroll.offset_top = -84
	_scroll.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_scroll)
	_tip_box = LazyFx.g("UI").vbox(6)
	_scroll.add_child(_tip_box)
	if ResourceLoader.exists("res://assets/ui_bl/scroll_roller.png"):
		var rt: Texture2D = load("res://assets/ui_bl/scroll_roller.png")
		# tek sopa: kâğıdın üst kenarı boyunca (sağdaki kartın dışında boşta duruyordu, 2026-12-24 kullanıcı: kaldır).
		# Uç başlıkları bozulmasın diye yalnız orta bölüm uzar
		var r := NinePatchRect.new()
		r.texture = rt
		r.patch_margin_left = 109
		r.patch_margin_right = 109
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_scroll.add_child(r)
		r.set_meta("rulo", true)
		_scroll.resized.connect(_place_rollers)
		_scroll.sort_children.connect(_place_rollers)
	_tip_i = randi() % tips().size()
	_show_tip(false)
	# sağ alt: ensō döner, aşama yazısı, fırça ilerleme
	var br = Control.new()
	br.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	br.position = Vector2(-560, -170)
	br.size = Vector2(470, 110)
	br.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(br)
	_spin = TextureRect.new()
	_spin.texture = load("res://assets/ui_bl/shuriken.png") if ResourceLoader.exists("res://assets/ui_bl/shuriken.png") else LazyFx.g("UI")._t("enso")
	_spin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_spin.stretch_mode = TextureRect.STRETCH_SCALE
	_spin.size = Vector2(64, 64)
	_spin.position = Vector2(406, 0)
	_spin.pivot_offset = Vector2(32, 32)
	if not ResourceLoader.exists("res://assets/ui_bl/shuriken.png"):
		_spin.modulate = LazyFx.g("UI").ACCENT
	_spin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	br.add_child(_spin)
	var l = LazyFx.g("UI").label("Dünya yükleniyor...", 20, LazyFx.g("UI").TEXT, HORIZONTAL_ALIGNMENT_RIGHT, true)
	l.name = "L"
	l.position = Vector2(0, 14)
	l.size = Vector2(394, 32)
	l.clip_text = true
	br.add_child(l)
	_bar = ProgressBar.new()
	_bar.name = "B"
	_bar.max_value = 1.0
	_bar.show_percentage = false
	_bar.visible = false   # değer taşıyıcı: çizimi fırça darbesi yapar
	add_child(_bar)
	_stroke = Control.new()
	_stroke.position = Vector2(0, 62)
	_stroke.size = Vector2(470, 40)
	_stroke.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stroke.draw.connect(_draw_stroke)
	br.add_child(_stroke)
	_bar.value_changed.connect(func(_v): _stroke.queue_redraw())
	# ipucu döngüsü
	var tm = Timer.new()
	tm.wait_time = 7.0
	tm.autostart = true
	tm.process_mode = Node.PROCESS_MODE_ALWAYS
	tm.timeout.connect(func():
		_tip_i = (_tip_i + 1) % tips().size()
		_show_tip(true))
	add_child(tm)


func _process(dt: float) -> void:
	if _spin:
		_spin.rotation += dt * 5.0
	if _photo:   # yavaş yaklaşma + kayma
		_kb += dt
		var z := 1.12 + 0.05 * sin(_kb * 0.05)
		_photo.size = size * z
		_photo.position = -size * (z - 1.0) * 0.5 + Vector2(sin(_kb * 0.03) * size.x * 0.02, 0.0)


## İlerleme: koyu fırça oluğu üstünde, değer kadar uzayan kırmızı fırça darbesi (kuyruk ucu her zaman görünür)
func _draw_stroke() -> void:
	var w := _stroke.size.x
	var h := _stroke.size.y
	_stroke.draw_style_box(LazyFx.g("UI").brush(Color(1, 0.95, 0.88, 0.07), "a", 0), Rect2(0, 0, w, h))   # oluk: tam boy soluk darbe
	var v := clampf(_bar.value, 0.0, 1.0)
	if v > 0.001:
		var fw := 140.0 + (w - 140.0) * v   # 9 dilimli doku en az baş + kuyruk kadar
		var a := clampf(v / 0.05, 0.0, 1.0)
		_stroke.draw_style_box(LazyFx.g("UI").brush(Color(Color(0.95, 0.5, 0.12), a), "a", 0), Rect2(0, 4, fw, h - 8))
	var pf = LazyFx.g("UI").font(true)
	var pt := "%d%%" % roundi(v * 100.0)
	_stroke.draw_string(pf, Vector2(w - pf.get_string_size(pt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x - 60, h + 8), pt, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(LazyFx.g("UI").TEXT, 0.6))


func _place_rollers() -> void:
	for r in _scroll.get_children():
		if r is NinePatchRect and r.has_meta("rulo"):
			var b: float = 30.0 / maxf(1.0, r.texture.get_height())   # doku boyunda çizilip küçültülür: uçlar oranını korur
			r.scale = Vector2(b, b)
			r.size = Vector2((_scroll.size.x + 36.0) / b, r.texture.get_height())
			r.position = Vector2(-18.0, -18.0)


func _show_tip(fade: bool) -> void:
	var tl: Array = tips()[_tip_i]
	var fill = func() -> void:
		for c in _tip_box.get_children():
			c.queue_free()
		var head = LazyFx.g("UI").hbox(10)
		head.add_child(LazyFx.g("UI").seal("知", 26.0))
		var hl = LazyFx.g("UI").label("İPUCU", 14, Color(0.62, 0.16, 0.08), HORIZONTAL_ALIGNMENT_LEFT, true)
		hl.add_theme_constant_override("shadow_outline_size", 0)
		hl.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
		head.add_child(hl)
		_tip_box.add_child(head)
		var ti = LazyFx.g("UI").label(String(tl[0]), 32, Color(0.16, 0.11, 0.07), HORIZONTAL_ALIGNMENT_LEFT, true)
		ti.add_theme_constant_override("shadow_outline_size", 0)
		ti.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
		ti.add_theme_font_override("font", LazyFx.g("UI").title_font())
		_tip_box.add_child(ti)
		_tip_box.add_child(LazyFx.g("UI").brush_line(130, Color(0.95, 0.5, 0.12)))
		var body = LazyFx.g("UI").label(String(tl[1]), 19, Color(0.24, 0.18, 0.12))
		body.add_theme_constant_override("shadow_outline_size", 0)
		body.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
		body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		body.custom_minimum_size = Vector2(760, 0)
		_tip_box.add_child(body)
	if not fade:
		fill.call()
		return
	var tw = create_tween()
	tw.tween_property(_tip_box, "modulate:a", 0.0, 0.35)
	tw.tween_callback(fill)
	tw.tween_property(_tip_box, "modulate:a", 1.0, 0.45)
