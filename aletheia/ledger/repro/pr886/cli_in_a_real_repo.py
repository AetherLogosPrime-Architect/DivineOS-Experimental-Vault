"""#886 new head: the COMMAND itself (`cold-read start`) run through the real click group in a real small git repository.
usage: python -X utf8 -B cli_in_a_real_repo.py <merged tree root>"""
import os, sys, pathlib, subprocess, tempfile
root = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "src"))
import click
from click.testing import CliRunner
from divineos.cli import cold_read_commands as c
cli = click.Group(); c.register(cli)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="cli886_")); repo = tmp / "r"; repo.mkdir()
def sh(*a): return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@e.invalid", *a], capture_output=True, text=True, check=True).stdout
sh("init", "-q", "-b", "main"); (repo / "mod.py").write_text("def f():\n    return 1\n", encoding="utf-8"); sh("add", "-A"); sh("commit", "-q", "-m", "c0")
sh("checkout", "-q", "-b", "feat"); (repo / "mod.py").write_text("def f():\n    return 2\n\ndef g():\n    return 3\n", encoding="utf-8"); sh("add", "-A"); sh("commit", "-q", "-m", "feat")
sh("checkout", "-q", "main"); (repo / "other.py").write_text("x = 1\n", encoding="utf-8"); sh("add", "-A"); sh("commit", "-q", "-m", "main moves")
before = sh("status", "--porcelain") + sh("rev-parse", "HEAD") + sh("worktree", "list")
os.chdir(repo)
r = CliRunner().invoke(cli, ["cold-read", "start", "feat", "--base", "main", "--no-ablation", "--reason", "scratch repo has no tests"])
print("exit", r.exit_code, "|", (repr(r.exception) if r.exception else "no exception"))
out = r.output
print("lists the branch's own file, not main's later one:", "mod.py" in out and "other.py" not in out)
print("names the branch's own symbols:", "f" in out and "g" in out)
print("says the with-and-without run was skipped, with the reason:", "scratch repo has no tests" in out)
print("repo left exactly as found:", before == sh("status", "--porcelain") + sh("rev-parse", "HEAD") + sh("worktree", "list"), "| files written by the command:", sorted(p.name for p in repo.iterdir() if p.is_file() and p.name not in ("mod.py", "other.py")))
r2 = CliRunner().invoke(cli, ["cold-read", "start", "no-such-branch", "--base", "main", "--no-ablation", "--reason", "x"])
print("unknown branch: exit", r2.exit_code, "| says why:", "no-such-branch" in (r2.output + str(r2.exception)))
r3 = CliRunner().invoke(cli, ["cold-read", "start", "feat", "--base", "main", "--no-ablation"])
print("skip with no reason: exit", r3.exit_code, "| refused:", r3.exit_code != 0)
print("--- first lines of the page:"); print("\n".join(out.splitlines()[:14]))
