# bl.sh betik.py [-- değiştirgeler] : tek Blender, 4 iş parçacığı, en az 4 GB boş bellek
# kilit yalnız bizim sürecimizi teke indirir; başka ajanların Blender’ı ayrı, onun için bellek eşiği 5 GB
cd "/d/Naruto 3D Game"
for i in $(seq 1800); do      # ortak kilit (rüzgâr ajanı da aynısını kullanır): sık dene, bellek azsa geri bırak
  if mkdir _tmp/KILIT_blender 2>/dev/null; then
    mb=$(powershell -NoProfile -c "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)")
    [ "$mb" -ge 4096 ] && ok=1 && break
    rmdir _tmp/KILIT_blender; sleep 10
  fi
  sleep .3
done
[ -z "$ok" ] && echo "BEKLEDI: bos $mb MB / baska blender" && exit 3
trap 'rmdir "/d/Naruto 3D Game/_tmp/KILIT_blender"' EXIT
b=$1; shift
./tools/ext/blender-4.2.9-windows-x64/blender.exe -b -t 4 --python plan/blender/taijutsu/$b "$@" 2>&1 | grep -vE "^(Blender|INFO|Read|Fra:|Saved|[0-9:]+ \| INFO)|^$|Warning"
