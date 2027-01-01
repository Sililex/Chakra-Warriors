extends RefCounted
## Sabit disk (HDD) açılışı (2026-12-30 oyuncu: "HDD'de yükleme 1 saat, SSD'de 20 sn"): oyun paketi binlerce dağınık parçadan okunuyor,
## her parçada disk kafası yer değiştiriyor. Yavaş disk ölçülünce paket yüklemeden önce baştan sona SIRAYLA okunur; işletim sistemi
## boş bellekte tutar, asıl yükleme bellekten gelir. SSD'de (ya da paket zaten bellekteyken) ölçüm ~5 ms sürer ve hiçbir şey yapılmaz.
const PAY := 2500 * 1048576      # oyunun kendisine bırakılan boş bellek
const BLOK := 8 * 1048576
const YAVAS_MS := 3.0            # rastgele okuma başına; SSD ~0,1, sabit disk 8-15

var _bitti := 0
var _toplam := 0
var _dur := false


static func paket() -> String:
	if OS.has_environment("DISK_DENE"):
		return OS.get_environment("DISK_DENE")
	if not OS.has_feature("template") or OS.has_feature("mobile"):
		return ""
	var y := OS.get_executable_path().get_basename() + ".pck"
	return y if FileAccess.file_exists(y) else ""


static func gecikme(yol: String) -> float:
	var f := FileAccess.open(yol, FileAccess.READ)
	if f == null:
		return 0.0
	var n := f.get_length()
	var t0 := Time.get_ticks_usec()
	for i in 16:
		f.seek(int(n * (0.03 + 0.94 * fposmod(i * 0.618034, 1.0))))
		f.get_buffer(4096)
		if Time.get_ticks_usec() - t0 > 600000:
			return (Time.get_ticks_usec() - t0) / 1000.0 / (i + 1)
	return (Time.get_ticks_usec() - t0) / 16000.0


## ilerleme: func(oran 0..1). Yavaş disk değilse hemen döner
func calis(agac: SceneTree, ilerleme: Callable) -> void:
	var yol := paket()
	if yol == "":
		return
	var ms := gecikme(yol)
	var bos := int(OS.get_memory_info().get("free", 0))
	var f := FileAccess.open(yol, FileAccess.READ)
	if f == null:
		return
	_toplam = mini(f.get_length(), maxi(0, bos - PAY))
	f = null
	print("DİSK gecikme %.2f ms, boş bellek %d MB, paket okunacak %d MB" % [ms, bos / 1048576, _toplam / 1048576])
	if (ms < YAVAS_MS and not OS.has_environment("DISK_DENE")) or _toplam < 200 * 1048576:
		return
	var t0 := Time.get_ticks_msec()
	var th := Thread.new()
	if th.start(_oku.bind(yol)) != OK:
		return
	while th.is_alive():
		ilerleme.call(float(_bitti) / _toplam)
		await agac.process_frame
		if Time.get_ticks_msec() - t0 > 240000:   # çok yavaş disk: dört dakikadan fazla bekletme
			_dur = true
	th.wait_to_finish()
	print("DİSK paket sırayla okundu: %d MB, %.1f sn" % [_bitti / 1048576, (Time.get_ticks_msec() - t0) / 1000.0])


func _oku(yol: String) -> void:
	var f := FileAccess.open(yol, FileAccess.READ)
	if f == null:
		return
	while _bitti < _toplam and not _dur:
		var b := f.get_buffer(mini(BLOK, _toplam - _bitti))
		if b.is_empty():
			return
		_bitti += b.size()
