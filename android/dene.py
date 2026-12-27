import subprocess,time,re,os
os.makedirs("sonuc",exist_ok=True); L=open("sonuc/log.txt","w")
def a(*c,b=False):
    r=subprocess.run(["adb",*c],capture_output=True,timeout=120).stdout
    return r if b else r.decode("utf-8","replace")
def log(*x): print(*x,flush=True); print(*x,file=L,flush=True)
n=[0]; CX=1263 if a('shell','getprop','ro.build.version.sdk').strip()=='33' else 1200; izin=False; son_kur=0
def shot(w): n[0]+=1; open("sonuc/%02d_%s.png"%(n[0],w),"wb").write(a("exec-out","screencap","-p",b=True))
def ver(): return re.findall(r"versionName=(\S+)",a("shell","dumpsys","package","org.velanya.velanya"))[:1]
def tap(x,y): a("shell","input","tap",str(x),str(y))
def ui():
    a("shell","uiautomator","dump","/sdcard/u.xml"); return a("shell","cat","/sdcard/u.xml")
a("shell","settings","put","secure","immersive_mode_confirmations","confirmed")
log(a("install","t.apk")); log("kurulu",ver()); a("logcat","-c")
a("shell","am","start","-n","org.velanya.velanya/org.kivy.android.PythonActivity"); time.sleep(60)
m=re.search(r'text="Got it"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',ui())
if m: b=list(map(int,m.groups())); tap((b[0]+b[2])//2,(b[1]+b[3])//2); time.sleep(10)
shot("baslik")
log(a("shell","dumpsys","window","displays")[:400])
tap(CX,648); time.sleep(8); shot("guncelleme"); tap(CX,817); time.sleep(3); shot("iniyor")
son=time.time()+420; ek=set(); ok=False
while time.time()<son:
    x=ui(); ts=re.findall(r'text="([^"]+)"',x); k=tuple(ts)
    if k not in ek: ek.add(k); log(ts); shot("ekran")
    if ver()!=["1.0.1"]: ok=True; break
    def bas(p):
        for m in re.finditer(r"<node[^>]*>",x):
            q=m[0]; t=re.search(r' text="([^"]*)"',q)[1]
            if re.fullmatch(p,t,re.I):
                b=list(map(int,re.findall(r"\d+",re.search(r'bounds="([^"]+)"',q)[1]))); tap((b[0]+b[2])//2,(b[1]+b[3])//2); log("bas",t); return True
    if any("Allow from this source" in t for t in ts):
        if not izin: bas("Allow from this source"); izin=True; time.sleep(5)
        shot("izin"); a("shell","input","keyevent","4"); time.sleep(5)
    elif izin and not ts and time.time()-son_kur>45:         # oyun yeniden acildi: Kur dugmesi
        time.sleep(30); shot("yeniden"); tap(CX,817); son_kur=time.time(); log("Kur'a basildi")
    else: bas("Settings|Update|Install|Install anyway|Continue")
    time.sleep(3)
log("SONUC",ok,ver()); time.sleep(5); x=ui(); log(re.findall(r'text="([^"]+)"',x)); shot("kuruldu")
m=re.search(r'text="Open"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',x)
if m: b=list(map(int,m.groups())); tap((b[0]+b[2])//2,(b[1]+b[3])//2); time.sleep(75); shot("yeni_surum")
open("sonuc/logcat.txt","w").write("\n".join(l for l in a("logcat","-d").splitlines() if re.search("python|AndroidRuntime|velanya|PackageInst|InstallS",l,re.I))[-200000:])
