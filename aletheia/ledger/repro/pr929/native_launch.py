import subprocess, os, sys
SH="C:/Users/aethe/Documents/Aletheia/local_only/shim929"
WT="C:/Users/aethe/Documents/Aletheia/house_checkout/wt/p929m"
GB="C:/Program Files/Git/bin/bash.exe"
for name in sys.argv[1:]:
    env=dict(os.environ); env["PATH"]=SH+os.pathsep+env["PATH"]
    try: os.remove(SH+"/selected.txt")
    except OSError: pass
    r=subprocess.run([GB,"-c",f"cd '{WT}' && bash {SH}/{name}"],capture_output=True,text=True,env=env,cwd=WT)
    scope=[l for l in r.stderr.splitlines() if "scope" in l or "running" in l]
    n=sum(1 for _ in open(SH+"/selected.txt",encoding="utf-8")) if os.path.exists(SH+"/selected.txt") else None
    print(f"{name:12s} launched from a NATIVE python process -> selected files: {n} | " + (" | ".join(x[14:120] for x in scope)))
