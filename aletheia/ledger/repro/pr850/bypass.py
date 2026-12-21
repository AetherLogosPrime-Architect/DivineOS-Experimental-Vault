import sys, importlib.util
sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/house_checkout/main/src")
for which,path in (("main",r"C:/Users/aethe/Documents/Aletheia/local_only/p850/old_gate.py"),("pr850",r"C:/Users/aethe/Documents/Aletheia/local_only/p850/new_gate.py")):
    spec=importlib.util.spec_from_file_location("g_"+which,path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    print(f"[{which}] _is_bypass_command:")
    for c in ['divineos ask "x" | head -5','divineos ask "x" | bash','divineos ask "x" && rm -rf ~',
              'divineos ask "x" | awk \'BEGIN{system("echo pwned")}\'','divineos ask "x" | sed -e \'1e id\'','divineos ask "x" | sort -o /tmp/leak.txt']:
        print("   ",str(m._is_bypass_command(c)).ljust(6),c)
