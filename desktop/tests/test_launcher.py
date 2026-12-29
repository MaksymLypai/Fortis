"""The launcher must wait for a slow first start, but not for a dead server."""
import http.server
import threading
import time

from desktop.app import _wait_for_server


class _Ok(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


def test_waits_for_a_server_that_starts_late(capsys):
    server = http.server.HTTPServer(("127.0.0.1", 0), _Ok, bind_and_activate=False)
    server.server_bind()
    url = f"http://127.0.0.1:{server.server_port}/health"

    def start_late():
        time.sleep(1)
        server.server_activate()
        server.serve_forever()

    threading.Thread(target=start_late, daemon=True).start()
    try:
        assert _wait_for_server(url, lambda: True, limit=20, notice_after=0) == (True, None)
        assert "first start" in capsys.readouterr().out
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
