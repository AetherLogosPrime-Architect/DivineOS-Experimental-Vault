import sys; sys.path.insert(0, r"C:/Users/aethe/Documents/Aletheia/local_only/exp929")
from exp import *
def base_repo(name, files):
    r=fresh(name)
    for k,v in files.items(): write(r,k,v)
    commit(r,"base"); return r
def merge(r, theirs_edit, mine_edit, in_merge=None):
    git(r,"checkout","-q","-b","theirs"); [write(r,k,v) for k,v in theirs_edit.items()]; commit(r,"theirs")
    git(r,"checkout","-q","main"); git(r,"checkout","-q","-b","mine"); [write(r,k,v) for k,v in mine_edit.items()]; commit(r,"mine")
    m=sh(["git","merge","--no-commit","--no-ff","theirs"],r); assert (r/".git/MERGE_HEAD").exists(), m.stdout+m.stderr
    if in_merge: [write(r,k,v) for k,v in in_merge.items()]; git(r,"add","-A")
PYTEST="[pytest]\npythonpath = .\n"
