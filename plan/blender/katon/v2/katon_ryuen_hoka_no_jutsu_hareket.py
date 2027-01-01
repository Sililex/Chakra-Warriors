# katon_ryuen_hoka_no_jutsu: atış hareketi 60 kare/sn (kural 27). Anahtarlar yapan.py'deki onaylı koreografiyle aynı; zamanlama (pre / post) değişmedi.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_ryuen_hoka_no_jutsu"] = 60
sys.argv = [sys.argv[0], "--", "katon_ryuen_hoka_no_jutsu"]
yapan.main()
