extends RefCounted
## Ana iş parçacığının arka plandaki işi GÜVENLE beklemesi. Arka görev model kurarken çizim sunucusundan cevap bekler; o cevabı
## yalnız ana iş parçacığı verir. Ana iş parçacığı düz Mutex.lock() / wait_for_task_completion() ile uyursa ikisi birbirini sonsuza
## dek bekler: yeni oyun Iwagakure'de başlayınca yükleme ekranı kilitleniyordu (ev seti hem arkada hem ana akışta isteniyor).
## Burada beklerken çizim kuyruğu işletilir. Arka görevle paylaşılan ve içinde model / doku kurulan HER kilit bununla alınır.


static func lock(mx: Mutex) -> void:
	if OS.get_thread_caller_id() != OS.get_main_thread_id():
		mx.lock()
		return
	while not mx.try_lock():
		RenderingServer.force_sync()
		OS.delay_usec(200)


static func task(id: int) -> void:
	if OS.get_thread_caller_id() == OS.get_main_thread_id():
		while not WorkerThreadPool.is_task_completed(id):
			RenderingServer.force_sync()
			OS.delay_usec(200)
	WorkerThreadPool.wait_for_task_completion(id)
