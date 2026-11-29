"""Launch the Flask web interface in a native desktop window."""
import threading
import time
import webview
from werkzeug.serving import make_server
from web_app import app, initialize_database


class ServerThread(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.server = make_server("127.0.0.1", 5050, app)

    def run(self):
        self.server.serve_forever()

    def stop(self):
        self.server.shutdown()


if __name__ == "__main__":
    initialize_database()
    server = ServerThread()
    server.start()
    time.sleep(0.5)
    try:
        webview.create_window(
            "Northstar Library", "http://127.0.0.1:5050",
            width=1440, height=920, min_size=(1050, 700)
        )
        webview.start()
    finally:
        server.stop()
