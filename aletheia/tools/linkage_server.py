#!/usr/bin/env python
"""The warm helper for my memory search: holds the two small models so a message is answered in a moment, not in nine seconds.

Listens on 127.0.0.1 only, wants a secret from a file in my folder on every request, and leaves by itself after twelve idle hours.
It reads my own notes (through linkage_search.OneThing) and writes only its secret and a small log in my folder's local_only.
Run with a python that has sentence_transformers (the house venv's library is only a library; none of its code is loaded).
"""
import json
import os
import pathlib
import secrets
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import linkage_search  # noqa: E402
import pins  # noqa: E402

PORT = int(os.environ.get("ALETHEIA_LINKAGE_PORT", "8777"))
STATE = linkage_search.SEAT.parent / "local_only" / "linkage"
TOKEN = STATE / "token"
IDLE_EXIT = 12 * 3600      # was 2 h: a slow afternoon put it to sleep before his next message (2026-12-23)


def token():
    """The secret the hook and the helper share. Made once, kept in my folder."""
    STATE.mkdir(parents=True, exist_ok=True)
    if not TOKEN.exists():
        TOKEN.write_text(secrets.token_hex(16), encoding="utf-8")
    return TOKEN.read_text(encoding="utf-8").strip()


def note_time(refresh, look, log=None):
    """How long one answer took, part by part. Never the message. 2026-12-23: a lookup overran six seconds and nothing said why."""
    log = log or STATE / "timing.log"
    try:
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} reread={refresh:.2f}s search={look:.2f}s{'  SLOW' if refresh + look > 3 else ''}\n")
    except OSError:
        pass  # a missing stopwatch line must not cost the answer


def make_handler(search, secret, touched):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):  # quiet: nothing about messages is logged
            pass

        def _send(self, code, body):
            data = json.dumps(body).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            touched[0] = time.time()
            # read what was sent before answering at all: closing on unread bytes makes Windows drop the line, and the caller gets
            # "connection aborted" where it should get "wrong secret" (seen 1 run in a few, 2026-12-23)
            try:
                length = max(0, min(int(self.headers.get("Content-Length", "0")), 1_000_000))
            except ValueError:
                length = 0
            sent = self.rfile.read(length)
            if self.headers.get("X-Seat-Secret") != secret:
                return self._send(403, {"error": "wrong secret"})
            try:
                body = json.loads(sent or b"{}")
                t0 = time.time()
                said = str(body.get("message", ""))
                hit = search.one(said)  # answer from what is already read; the asker is waiting
                pinned = pins.matching(said, search._vec, pins.load()) if hasattr(search, "_vec") else []
                look = time.time() - t0
            except Exception as exc:  # noqa: BLE001 - said to the caller, never swallowed
                return self._send(500, {"error": f"{type(exc).__name__}: {exc}"})
            found = None
            if hit is not None:
                score, path, day, sentence = hit
                found = {"score": round(float(score), 3), "note": path.name, "day": day, "sentence": sentence}
            self._send(200, {"hit": found, **({"pins": pinned} if pinned else {})})
            # then take in what changed, for the next message (2026-12-25: rereading first cost 10 s on a busy machine
            # and the asker had already given up, so nothing at all was looked up)
            t1 = time.time()
            try:
                search.refresh_if_changed()
            except Exception as exc:  # noqa: BLE001 - said out loud; the answer has already gone
                print(f"reread failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            note_time(time.time() - t1, look)

    return Handler


class Server(HTTPServer):
    allow_reuse_address = False     # on Windows "reuse" lets a second helper share the port; there must only ever be one


def main():
    secret = token()
    # take the door BEFORE loading the models: a second copy finds it taken and leaves at once
    server = Server(("127.0.0.1", PORT), BaseHTTPRequestHandler)
    search = linkage_search.OneThing()
    touched = [time.time()]
    server.RequestHandlerClass = make_handler(search, secret, touched)

    def idle():
        while time.time() - touched[0] < IDLE_EXIT:
            time.sleep(60)
        server.shutdown()

    threading.Thread(target=idle, daemon=True).start()
    server.serve_forever()


if __name__ == "__main__":
    main()
