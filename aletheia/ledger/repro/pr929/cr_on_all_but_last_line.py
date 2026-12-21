import subprocess, os
GB="C:/Program Files/Git/bin/bash.exe"
REAL="C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
snippet = r'''
for N in 2 3 10 53; do
  out="$("%s" -c "
for i in range($N): print('IMPORTS\tdir/file%%d__init__.py' %% i)
")"
  total=0; withcr=0
  while IFS=$'\t' read -r kind hit; do total=$((total+1)); [[ "$hit" == *$'\r' ]] && withcr=$((withcr+1)); done <<< "$out"
  echo "lines=$N read=$total with-CR=$withcr"
done
''' % REAL
r=subprocess.run([GB,"-c",snippet],capture_output=True,text=True)
print(r.stdout, r.stderr[-300:])
