extends Node
## Test sunucusuna canlı kod yükleme (_tmp/ts.py yazar: _tmp/ts/hot.txt). Satırlar:
##   R <yol>        betiği yeniden derle (örneği yoksa durağan değişkenler de sıfırlanır)
##   K <yol>        yeniden derle, durağan değişkenleri koru
##   S <yol>        gölgelendirici metnini yenile
##   C <yol> <ad>   durağan sözlük önbelleğini boşalt (eski malzeme / örgü kalmasın)
var main: Node


func _ready() -> void:
	if main._ts_warm:
		get_tree().set_meta("ts_sicak", true)   # sıcak oturum bozulmasın
	var t0 := Time.get_ticks_msec()
	var bad := 0
	var n := 0
	for l in FileAccess.get_file_as_string("res://../_tmp/ts/hot.txt").split("\n", false):
		var p := l.strip_edges().split(" ")
		if p[0] == "C":
			if ResourceLoader.has_cached(p[1]):
				var d = (load(p[1]) as GDScript).get(p[2])
				if d is Dictionary and not d.is_read_only():
					d.clear()
			continue
		if not ResourceLoader.has_cached(p[1]):
			if load(p[1]) == null:   # henüz yüklenmemiş / yeni dosya: ilk yükleme zaten güncel metni okur
				bad += 1
			n += 1
			continue
		if p[0] == "S":
			(load(p[1]) as Shader).code = FileAccess.get_file_as_string(p[1])
			n += 1
			continue
		var sc: GDScript = load(p[1])
		sc.source_code = FileAccess.get_file_as_string(p[1])
		var e := ERR_ALREADY_IN_USE
		if p[0] == "R":
			e = sc.reload(false)
		if e == ERR_ALREADY_IN_USE:
			e = sc.reload(true)
		if e != OK:
			bad += 1
			print("HOT_HATA ", p[1], " ", error_string(e))
		n += 1
	print("HOT_OK %d hata=%d %d ms" % [n, bad, Time.get_ticks_msec() - t0])
	get_tree().quit()
