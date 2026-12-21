"""#832: does _names_pr(7) match what a person writes? main vs merged. Each row: text, and whether it SHOULD name PR 7.
usage: python -X utf8 -B names_probe.py <landing_homework.py>   (the function is lifted by exec, no house import needed)"""
import sys, re, pathlib, ast
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
tree = ast.parse(src); fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_names_pr")
ns = {"re": re}; exec(compile(ast.Module([fn], []), "x", "exec"), ns); names = ns["_names_pr"](7)
rows = [  # (text, should name PR 7)
 ("#7", True), ("PR #7", True), ("PR 7", True), ("PR-7", True), ("pr7", True), ("pull 7", True), ("pull request 7", True), ("Pull Request #7", True),
 ("pull-request 7", True), ("PR No. 7", True), ("pr/7", True), ("https://github.com/o/r/pull/7", True), ("https://github.com/o/r/pull/7/files", True),
 ("(#7)", True), ("see #7.", True), ("#7, #8", True), ("PR: 7", True), ("PR#7", True), ("the PR 7 round", True), ("PR 7 changes the warning", True), ("PR 7 files a round", True),
 ("PR number 7", True), ("PRs 7 and 9", True), ("PRs #7 and #9", True), ("pulls 7", True), ("PR (7)", True), ("pull request: #7", True), ("PR\n7", True), ("PR  7", True), ("Pull req 7", True),
 ("PR #7/#8", True), ("PR 7:", True), ("[#7]", True), ("pr 7's round", True), ("PR 7-th", False),
 ("#70", False), ("#7th", False), ("PR 70", False), ("PR 7th", False), ("issue#7", False), ("pull 5 commits", False), ("pr 5 files", False), ("pull 7 commits", False), ("pull 7 times", False),
 ("issue #7", True), ("PR 7.5 ms", False), ("PR 7,000 rows", False), ("pull 7 more", False), ("PR 7x", False), ("#7a", False), ("abc#7", False), ("v1.7", False), ("release 7", False),
]
miss = [(t, s) for t, s in rows if s and not names.search(t)]
wrong = [(t, s) for t, s in rows if not s and names.search(t)]
print(f"rows {len(rows)}   MISSED a real naming (the quiet direction): {len(miss)}   MATCHED a non-naming (a spare warning): {len(wrong)}")
for t, _ in miss: print("   missed :", repr(t))
for t, _ in wrong: print("   matched:", repr(t))
