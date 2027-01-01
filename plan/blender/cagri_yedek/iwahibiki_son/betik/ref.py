"""ref.py <klasor> <Sayfa,Sayfa...> : naruto.fandom api.php'den sayfa gorsellerini indirir (en cok 14)"""
import sys,os,json,urllib.request,urllib.parse,re
d=os.path.join(r"D:\Naruto 3D Game\refs\kuchiyose",sys.argv[1]); os.makedirs(d,exist_ok=True); U={"User-Agent":"Mozilla/5.0"}
def get(q): return json.load(urllib.request.urlopen(urllib.request.Request("https://naruto.fandom.com/api.php?"+urllib.parse.urlencode(dict(q,format="json")),headers=U),timeout=40))
for pg in sys.argv[2].split(","):
    r=get({"action":"query","titles":pg,"prop":"images","imlimit":"60","redirects":1}); n=0
    for p in r["query"]["pages"].values():
        print("==",p.get("title"),len(p.get("images",[])))
        for im in p.get("images",[]):
            t=im["title"]
            if not re.search(r"\.(png|jpe?g|webp)$",t,re.I) or re.search(r"icon|symbol|logo|nature|kekkei",t,re.I) or n>=14: continue
            q=get({"action":"query","titles":t,"prop":"imageinfo","iiprop":"url|size"})
            for x in q["query"]["pages"].values():
                for ii in x.get("imageinfo",[]):
                    f=os.path.join(d,re.sub(r"[^\w.-]","_",t[5:]))
                    if not os.path.exists(f):
                        open(f,"wb").write(urllib.request.urlopen(urllib.request.Request(ii["url"],headers=U),timeout=60).read())
                    n+=1; print("  ",os.path.basename(f),ii["width"],ii["height"])
