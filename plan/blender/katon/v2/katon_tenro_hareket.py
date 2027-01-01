# katon_tenro v2 atış hareketi: eski klibin duruşu ve zamanlaması (yapan.py tanımı) aynen, 60 kare/sn (kural 27).
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["katon_tenro"] = 60
sys.argv = [sys.argv[0], "--", "katon_tenro"]
yapan.main()
