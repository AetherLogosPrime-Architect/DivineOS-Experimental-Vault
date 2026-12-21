import sys, importlib.util, os
which, path = sys.argv[1], sys.argv[2]
sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/house_checkout/main/src")
spec=importlib.util.spec_from_file_location("gate_"+which, path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
cmds=[
 'divineos correction "x" | head -5',                                   # control: a plain safe filter
 'divineos correction "x" | bash',                                       # control: an interpreter, must NOT be stripped
 'divineos correction "x" | awk \'{print $1}\'',                         # has $ so refused by the pattern (control)
 'divineos correction "x" | awk \'BEGIN{system("echo pwned")}\'',        # the claim under test
 'divineos correction "x" | sed -e \'1e id\'',                           # GNU sed execute command
 'divineos correction "x" | sort -o /tmp/leak.txt',                      # sort writes a file
]
for c in cmds:
    out=m._strip_safe_output_tail(c)
    print(("STRIPPED (treated as the bare remedy)" if out!=c else "left alone (not treated as safe)").ljust(40), "|", c[:76])
