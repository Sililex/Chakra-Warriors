import sys
for m in ("pyopenvdb","openvdb","skimage","scipy","numpy","PIL","numba"):
    try:
        k=__import__(m); print("HAVE",m,getattr(k,"__version__",""))
    except Exception as e: print("NO",m,e)
