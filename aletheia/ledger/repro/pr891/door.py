import sys
sys.path.insert(0, sys.argv[1])
from divineos.core.reach_check import _opened_in_stream
H="docs/drafts/  (54 more close drafts above 0.50, hidden by the cap of 8; search the folder for them)"
C="docs/drafts/  NOT SEARCHED BY MEANING (embedding model unavailable); 575 drafts there, read the ones on this topic by hand before writing another"
cases=[
 ("hidden item, a REAL look: Glob docs/drafts/*.md",        H,"draft-pile:hidden",(("Glob","docs/drafts/*.md"),)),
 ("hidden item, a REAL look: Grep in docs/drafts",           H,"draft-pile:hidden",(("Grep","docs/drafts"),)),
 ("hidden item, the NEW draft being written (Write)",        H,"draft-pile:hidden",(("Write","docs/drafts/my_brand_new_draft_2026-12-20.md"),)),
 ("could-not-look item, the NEW draft being written (Write)",C,"draft-pile:could-not-look",(("Write","docs/drafts/my_brand_new_draft_2026-12-20.md"),)),
 ("could-not-look item, Edit of an unrelated draft",         C,"draft-pile:could-not-look",(("Edit","docs/drafts/some_other_draft.md"),)),
 ("hidden item, nothing touched docs/drafts",                H,"draft-pile:hidden",(("Read","src/divineos/x.py"),)),
]
for label,art,origin,calls in cases:
    r=_opened_in_stream(art,calls,(),origin=origin)
    print(f"{('ANSWERED ' if r else 'unanswered'):10s} {label}   [{r}]")
