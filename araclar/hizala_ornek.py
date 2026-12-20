import json,re,sys
segs=[(0,1.49),(1.84,4.42),(4.83,6.19),(6.68,7.35),(7.68,9.58),(10.07,10.97),(11.33,12.24),(12.77,13.85),(14.20,15.49),(16.08,17.28),(17.50,18.41),(18.67,20.25),(20.66,21.74),(21.94,22.83),(23.10,24.02),(24.31,25.14),(25.58,26.38),(26.73,27.27),(27.48,27.78),(28.10,29.70),(29.96,31.09),(31.52,34.34),(34.78,38.21),(39.00,40.80)]
phr=["1866.","Liechtenstein, dev ordusuyla savaşa gidiyor...","Tam seksen asker!","Görevleri:","Alplerde bir dağ geçidini beklemek.","Gün geçiyor...","hafta geçiyor...","Ne bir düşman var,","ne tek bir kurşun sesi.","Sadece dağlar,","çam ormanları","ve sonsuz bir sessizlik.","Sonra haber geliyor:","Savaş bitti!","Ordu eve dönüyor.","Komutan sayıyor...","Seksen bir!","Bir dakika...","ne?","Savaşa seksen kişi gittiler,","bir kişi fazla döndüler.","O fazladan adamın kim olduğu hâlâ tartışılıyor.","İki yıl sonra Liechtenstein ordusunu tamamen kapattı.","Tarihin en kârlı savaşı."]
assert len(segs)==len(phr)
def syl(w):
    if w.startswith("1866"): return 9
    if w.lower().startswith("liechtenstein"): return 3
    return max(1,len(re.findall(r"[aeıioöuüâîûAEIİOÖUÜ]",w)))+0.3
out=[]
for (s,e),p in zip(segs,phr):
    ws=p.split(); tot=sum(syl(w) for w in ws); t=s
    for w in ws:
        d=(e-s)*syl(w)/tot; out.append({"w":w.rstrip(".") if w!="1866." else "1866","s":round(t,3),"e":round(t+d-0.01,3)}); t+=d
json.dump(out,open("words.json","w"),ensure_ascii=False,indent=0)
print(len(out),out[:3],out[-2:])
