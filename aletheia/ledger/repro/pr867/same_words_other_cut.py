"""#867: a line is kept out BY EXACT FINGERPRINT of its passage text. Ground truth for what that covers, with the real look():
a fake index of four passages (the embedder is faked so all score the same; only the kept-out filter is under test).
  A  the hurt line alone, day 1                        <- kept out
  A2 the very same text, said again on day 2           (same fingerprint)
  B  the same sentence inside a longer passage, day 3  (different cut of his words)
  C  the same sentence with a trailing word changed    (he said it a little differently)
usage: python -X utf8 same_words_other_cut.py <tree root>"""
import json, pathlib, sys, tempfile
root = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "src"))
import numpy as np
from divineos.core import his_words_door as door
SYN = "this synthetic line stands in for a hard thing he once said to us"
A  = SYN + " and it hurt"
A2 = A
B  = A + " so please fix the build before the evening is over"
C  = SYN + " and it hurt a lot"
items = [door.Passage(A, "2026-11-01", "t1"), door.Passage(A2, "2026-11-09", "t2"), door.Passage(B, "2026-11-12", "t3"), door.Passage(C, "2026-11-20", "t4")]
v = np.ones((4, 4), dtype=float); v /= np.linalg.norm(v, axis=1, keepdims=True)
door._load_index = lambda index_dir: (items, v)
door._embed_query = lambda text: v[0]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="same867_")); lst = tmp / "kept.json"
msg = "a perfectly ordinary message of his about the build tonight please"
def shown(): 
    d = door.look(msg, kept_out_path=lst, index_dir=tmp)
    return [h.passage.ts for h in d.hits], d.kept_out
print("before keeping anything out:", shown())
door.keep_out(A, why="a described hard line", by="probe", on="2026-12-21", path=lst, index_dir=tmp)
print("after keeping out A (shown passages, number dropped):", shown())
