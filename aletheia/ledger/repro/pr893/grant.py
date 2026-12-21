import sys, json, subprocess
sys.path.insert(0, sys.argv[1])
from divineos.core.build_flow import parse_cloud_run_list, cloud_grant
D=r"C:/Users/aethe/Documents/Aletheia/local_only/p893/"
text=subprocess.run(["git","-C",sys.argv[1]+"/..","show","HEAD:docs/cloud_run_branches.txt"],capture_output=True,text=True).stdout
L=parse_cloud_run_list(text,"c29c2217e833")
print("list parsed:",L is not None,"| entries:",len(L.branches),"| pins:",len(L.pins),"| window:",L.start,"to",L.end)
prs=[p for p in json.load(open(D+"open.json",encoding="utf-8")) if p["headRefName"].startswith("claude/")]
print(f"\nREAL open requests on claude/ branches: {len(prs)}")
granted=0
for p in prs:
    basis,why=cloud_grant(p["headRefName"],L,p["createdAt"][:10],p["headRefOid"])
    granted+= basis is not None
    print(f"  #{p['number']:<4} {p['headRefName'][:36]:36s} {'GRANTED' if basis else 'refused':8s} {why[:105]}")
print("granted:",granted,"of",len(prs))
print("\nHIS TWO ATTACKS, retried on the real function:")
b,w=cloud_grant("claude/unlisted-branch-x",L,"2026-11-03","a"*40); print(" 1 unlisted claude/ branch, in the window, any head:",("GRANTED" if b else "refused"),"-",w[:70])
name,pin="claude/elegant-thompson-5a2ozb","7dce53375caf"
b,w=cloud_grant(name,L,"2026-12-10",pin+"0"*28); print(" 2 listed branch opened AFTER the window, head = pin:",("GRANTED" if b else "refused"),"-",w[:70])
b,w=cloud_grant(name,L,"2026-11-03",pin+"0"*28); print(" 3 control: listed, opened in window, head = pin:     ",("GRANTED" if b else "refused"))
b,w=cloud_grant(name,L,"2026-11-03","33feaeed1cea"+"0"*28); print(" 4 the real head today (catch-up merge, 12-13):        ",("GRANTED" if b else "refused"),"-",w[:80])
print("\npin length accepted by the parser:")
for pn in ("abc1234","abc123"):
    t=text.replace("7dce53375caf",pn,1); Lx=parse_cloud_run_list(t,"x"); print("  ",len(pn),"chars ->","list readable" if Lx else "list rejected")
