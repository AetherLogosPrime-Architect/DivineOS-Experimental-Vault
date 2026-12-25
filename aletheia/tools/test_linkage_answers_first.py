"""The helper answers before it rereads, so a slow reread cannot cost the asker the answer."""
import json
import threading
import time
import urllib.request

import linkage_server as ls


class Slow:
    def __init__(self):
        self.reread = threading.Event()

    def one(self, message):
        return None

    def refresh_if_changed(self):
        time.sleep(3)
        self.reread.set()


def test_answer_comes_before_the_reread():
    search = Slow()
    server = ls.Server(("127.0.0.1", 0), ls.make_handler(search, "s", [0]))
    threading.Thread(target=server.handle_request, daemon=True).start()
    req = urllib.request.Request(f"http://127.0.0.1:{server.server_port}/", data=json.dumps({"message": "x"}).encode(),
                                 headers={"X-Seat-Secret": "s"}, method="POST")
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=10) as r:
        assert json.loads(r.read()) == {"hit": None}
    assert time.time() - t0 < 2
    assert search.reread.wait(10)
    server.server_close()
