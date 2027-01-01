#!/bin/bash
# boş RAM 2,5 GB'ın altındaysa bekler (en çok 100 sn)
for i in $(seq 1 20); do a=$(powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)"); [ "$a" -ge 2500 ] && { echo "bos $a MB"; exit 0; }; sleep 5; done; echo "bellek yok: $a MB"; exit 1
