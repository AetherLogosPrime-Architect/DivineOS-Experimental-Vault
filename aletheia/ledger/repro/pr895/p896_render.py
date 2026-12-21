import sys, re
sys.path.insert(0, sys.argv[2])
from divineos.core import retry_scope as rs
print(f"[{sys.argv[1]}] module loaded from:", rs.__file__)
t=rs.with_retry_scope("Gate says: add the missing marker.")
print(f"[{sys.argv[1]}] rendered refusal text, {len(t)} chars")
for pat in ["at most a single line","Zero new prose","at most a one-line","one-line lead-in","valid and often correct"]:
    print(f"   {pat!r:30s}", "PRESENT" if pat.lower() in t.lower() else "absent")
print("   ban on re-posting present?", "post the reply again" in t.lower() or "not repeating the reply" in t.lower())
print("   says it is never about speaking less?", "never about speaking less" in t)
fb=rs.RETRY_SCOPE_FALLBACK
print("   fallback text: cap-free:", not re.search(r"at most a one-line|single line", fb, re.I), "| keeps the ban:", "post the reply again" in fb.lower())
