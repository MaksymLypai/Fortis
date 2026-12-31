"""The launcher must wait for a slow first start, but not for a dead server."""
import http.server
import threading
import time

from desktop.app import _wait_for_server


class _ReadyOnThirdTry(http.server.BaseHTTPRequestHandler):
    tries = 0

    def do_GET(self):
        type(self).tries += 1
        self.send_response(200 if self.tries >= 3 else 503)
        self.end_headers()

    def log_message(self, *args):
        pass


def test_waits_for_a_server_that_is_not_ready_yet(capsys):
    # Counts requests instead of using a delay, so the result does not depend on timing.
    server = http.server.HTTPServer(("127.0.0.1", 0), _ReadyOnThirdTry)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/health"
        assert _wait_for_server(url, lambda: True, limit=20, notice_after=0) == (True, None)
        assert _ReadyOnThirdTry.tries == 3
        assert capsys.readouterr().out.count("first start") == 1
    finally:
        server.shutdown()
        server.server_close()


def test_stops_waiting_when_the_server_dies():
    started = time.monotonic()
    ok, error = _wait_for_server("http://127.0.0.1:9/health", lambda: False, limit=60)
    assert not ok and "the server stopped" in error
    assert time.monotonic() - started < 10


def test_gives_up_at_the_limit():
    ok, error = _wait_for_server("http://127.0.0.1:9/health", lambda: True, limit=0.5)
    assert not ok and error
