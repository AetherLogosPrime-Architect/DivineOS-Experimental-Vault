"""Ask the remote whether a pushed commit is there, and leave the answer where readers look.

Aletheia 2026-06-04 (knowledge_id ef01caf7-...): the recurring slip was reporting a push as landed from the feeling that it had,
without asking the remote. This script is the mechanical check. Grown 2026-12-18 (Aria, with Aether's cold read; walks
walk-b3119705dee1 and walk-7df926241467; docs/drafts/the_push_check_script_becomes_the_one_writer_of_the_per_branch_record_*) from
a one-branch compare into the ONE writer of the per-branch push record, so the hook and the push wrapper can both call it and
cannot disagree about one push.

Three answers, never two (the old script printed "the push likely did not land" for a remote it could not even reach):
  0  the remote's tip is the pushed sha            (record status: verified)
  1  the remote answered and it is not             (record status: not_on_remote)
  3  the question could not be asked, or the record could not be written (record status: could_not_check)
  2  --print-only found no ref (kept from the old script)

Rules that came from the findings:
- no default remote: omitted, it is chosen in git's own order (the branch's pushRemote, remote.pushDefault, the branch's upstream
  remote, the only remote) and, when nothing picks one, the answer is could-not-check, never a guess at origin;
- no default records folder: --write-record requires --records <dir>, so records cannot land where nothing reads them;
- a short sha is never accepted as a prefix of the remote's tip: it is resolved to the one full sha locally first, and the
  record only ever holds the full sha;
- the writer will not write `verified` unless the remote tip it read equals the sha (write_record raises);
- standard library only, so it runs under any interpreter with `python -I` and never imports the house.

## Usage

    # Check only (prints, writes nothing): is main on origin at my local main?
    python scripts/verify_push_landed.py --branch main --remote origin

    # Check and leave the record the readers use
    python scripts/verify_push_landed.py --write-record --records <seat folder>/push_verified --branch main --source hook

    # `git push origin HEAD:other` from feature: the remote branch is other, the pushed sha is feature's tip
    python scripts/verify_push_landed.py --write-record --records <dir> --branch other --local-branch feature --remote origin
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import quote

EXIT_VERIFIED = 0
EXIT_MISS = 1
EXIT_PRINT_ONLY_MISSING = 2
EXIT_COULD_NOT_CHECK = 3

_ASK_TIMEOUT_SECONDS = 20
_NAME_PART_LIMIT = 80  # longer encoded parts become a fingerprint: a file name is only a handle
_REPLACE_TRIES = 40
_REPLACE_PAUSE_SECONDS = 0.05


class CouldNotCheck(Exception):
    """The question could not be asked. Never read as the remote having said no."""


def _git(*args: str, timeout: int = 15) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, timeout=timeout, check=False
    )


def resolve_remote(local_branch: str) -> str:
    """Where a bare push of this branch goes, in git's own order; "" when nothing picks one."""
    for key in (f"branch.{local_branch}.pushRemote", "remote.pushDefault", f"branch.{local_branch}.remote"):
        done = _git("config", "--get", key)
        if done.returncode == 0 and done.stdout.strip():
            return done.stdout.strip()
    remotes = [r for r in _git("remote").stdout.split() if r]
    return remotes[0] if len(remotes) == 1 else ""


def _remote_is_configured(remote: str) -> bool:
    return _git("remote", "get-url", remote).returncode == 0


def _full_sha(text: str) -> str:
    """Resolve a user-supplied sha to ONE full commit sha, or refuse. Prefixes are never compared against the remote."""
    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", text):
        raise CouldNotCheck(f"--expected-sha {text!r} is not a sha of at least 7 hex characters")
    done = _git("rev-parse", "--verify", "--quiet", f"{text}^{{commit}}")
    if done.returncode != 0 or not re.fullmatch(r"[0-9a-f]{40}", done.stdout.strip()):
        raise CouldNotCheck(f"--expected-sha {text!r} does not resolve to one full commit sha here")
    return done.stdout.strip()


def _local_tip(local_branch: str) -> str:
    done = _git("rev-parse", "--verify", "--quiet", f"refs/heads/{local_branch}")
    if done.returncode != 0 or not done.stdout.strip():
        raise CouldNotCheck(f"local branch {local_branch} not found, so there is no sha to compare")
    return done.stdout.strip()


def ask_remote(remote: str, branch: str) -> str:
    """The remote's tip for refs/heads/<branch>, or "" when the remote ANSWERED and the branch is absent.

    A failure to ask raises CouldNotCheck: an empty answer from a remote that could not be reached is not the same fact.
    """
    try:
        done = _git("ls-remote", remote, f"refs/heads/{branch}", timeout=_ASK_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        raise CouldNotCheck(f"ls-remote against {remote} timed out") from None
    if done.returncode != 0:
        raise CouldNotCheck(f"ls-remote against {remote} failed (exit {done.returncode})")
    line = done.stdout.strip().split("\n")[0] if done.stdout.strip() else ""
    return line.split(maxsplit=1)[0].strip() if line else ""


def _name_part(text: str) -> str:
    encoded = quote(text, safe="")
    if len(encoded) <= _NAME_PART_LIMIT:
        return encoded
    return "h-" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:24]


def write_record(
    records: Path | str,
    *,
    remote: str,
    branch: str,
    status: str,
    reason: str,
    sha: str,
    remote_tip: str,
    source: str,
    pr_state: str,
) -> Path:
    """Write ONE record atomically. Raises ValueError rather than write a `verified` the tips do not support."""
    if status == "verified" and not (sha and remote_tip == sha):
        raise ValueError("refusing to write verified: the remote tip is not the pushed sha")
    folder = Path(records)
    folder.mkdir(parents=True, exist_ok=True)
    record = {
        "status": status,
        "reason": reason,
        "branch": branch,
        "remote": remote,
        "sha": sha,
        "remote_tip": remote_tip,
        "source": source,
        "pr_state": pr_state,
        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    target = folder / f"{_name_part(remote)}__{_name_part(branch)}.json"
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(record, handle)
        for attempt in range(_REPLACE_TRIES):
            try:
                os.replace(tmp, target)
                break
            except PermissionError:
                # Windows refuses a rename over a file another process is replacing at this very moment (found by
                # eight writers at once); the other writer finishes in milliseconds, so wait and try again.
                if attempt + 1 == _REPLACE_TRIES:
                    raise
                time.sleep(_REPLACE_PAUSE_SECONDS)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return target


def _leave_record(args: argparse.Namespace, **fields: str) -> int | None:
    """Write the record when asked. A failure to write is loud and exit 3, never silent."""
    if not args.write_record:
        return None
    try:
        write_record(args.records, source=args.source, pr_state=args.pr_state, **fields)
    except (OSError, ValueError) as exc:
        print(f"COULD-NOT-CHECK: could not write the record: {exc}", file=sys.stderr)
        return EXIT_COULD_NOT_CHECK
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Ask the remote whether a pushed commit is there. Exit 0 verified, 1 the remote answered and it is "
            "not, 3 could not ask. With --write-record, leave the per-branch record readers use."
        )
    )
    parser.add_argument("--branch", required=True, help="Branch name ON THE REMOTE to verify.")
    parser.add_argument("--local-branch", default=None, help="Local branch whose tip was pushed (default: --branch).")
    parser.add_argument("--remote", default=None, help="Remote name. Omitted: git's own order, never assumed origin.")
    parser.add_argument("--expected-sha", default=None, help="Sha the remote should be at (7+ hex, resolved to full).")
    parser.add_argument("--print-only", action="store_true", help="Print the remote SHA and exit 0 (no comparison).")
    parser.add_argument(
        "--retries",
        type=int,
        default=1,
        help="Asks to make when the answer is 'absent' or 'a different tip' (a lagging copy can say so for a push that "
        "did land). A FAILED ask is never retried.",
    )
    parser.add_argument("--retry-sleep", type=float, default=0.0, help="Seconds between those asks.")
    parser.add_argument("--write-record", action="store_true", help="Leave the per-branch record (needs --records).")
    parser.add_argument("--records", default=None, help="Folder for records. No default: it must be given.")
    parser.add_argument("--source", default="hand", choices=["hook", "wrapper", "hand"])
    parser.add_argument("--pr-state", default="unknown", choices=["merged", "open", "none", "unknown"])
    args = parser.parse_args(argv)

    if args.write_record and not args.records:
        print(
            "COULD-NOT-CHECK: --write-record needs --records <folder>; there is no default, so records cannot land "
            "where nothing reads them.",
            file=sys.stderr,
        )
        return EXIT_COULD_NOT_CHECK

    local_branch = args.local_branch or args.branch
    remote = args.remote or resolve_remote(local_branch)
    sha = ""

    def could_not_check(reason: str) -> int:
        failed = _leave_record(
            args,
            remote=remote,
            branch=args.branch,
            status="could_not_check",
            reason=reason,
            sha=sha,
            remote_tip="",
        )
        print(f"COULD-NOT-CHECK: {reason}", file=sys.stderr)
        return failed if failed is not None else EXIT_COULD_NOT_CHECK

    if not remote:
        return could_not_check(
            "no remote named and git's own rules (pushRemote, pushDefault, upstream, a single remote) do not pick one"
        )
    if not _remote_is_configured(remote):
        return could_not_check(f"remote {remote} is not configured in this repository")
    try:
        sha = _full_sha(args.expected_sha) if args.expected_sha else _local_tip(local_branch)
        remote_tip = ""
        tries = max(1, args.retries)
        for attempt in range(tries):
            remote_tip = ask_remote(remote, args.branch)  # a failed ask raises here and is never retried
            if remote_tip == sha:
                break
            if attempt + 1 < tries and args.retry_sleep > 0:
                time.sleep(args.retry_sleep)
    except CouldNotCheck as exc:
        return could_not_check(str(exc))

    if args.print_only:
        if not remote_tip:
            print(f"REMOTE_REF_MISSING: {remote}/{args.branch}", file=sys.stderr)
            return EXIT_PRINT_ONLY_MISSING
        print(remote_tip)
        return EXIT_VERIFIED

    # One stable line for any caller that must tell a missing ref from a different tip without reading a sentence.
    # It is printed only when the remote ANSWERED: its absence means the question could not be asked.
    print(f"REMOTE_TIP={remote_tip}")

    if remote_tip and remote_tip == sha:
        failed = _leave_record(
            args,
            remote=remote,
            branch=args.branch,
            status="verified",
            reason="the remote's tip is the pushed sha",
            sha=sha,
            remote_tip=remote_tip,
        )
        if failed is not None:
            return failed
        print(f"VERIFY-OK: {remote}/{args.branch} = {remote_tip} (matches {sha})")
        return EXIT_VERIFIED

    if not remote_tip:
        reason = f"branch {args.branch} is not on {remote} (the remote answered with no ref)"
    else:
        reason = f"the remote tip {remote_tip} is not the pushed sha {sha}"
    failed = _leave_record(
        args,
        remote=remote,
        branch=args.branch,
        status="not_on_remote",
        reason=reason,
        sha=sha,
        remote_tip=remote_tip,
    )
    if failed is not None:
        return failed
    print(f"VERIFY-FAIL: {reason}", file=sys.stderr)
    return EXIT_MISS


if __name__ == "__main__":
    sys.exit(main())
