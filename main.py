import asyncio
import threading
from flask import Flask

# === Discord Webhook Logging ===
import logging
import os
import requests
from collections import deque

class DiscordWebhookHandler(logging.Handler):
    def __init__(self, webhook_url, level=logging.WARNING):
        super().__init__(level)
        self.webhook_url = webhook_url
        self.queue = deque(maxlen=50)
        import threading
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()

    def emit(self, record):
        try:
            msg = self.format(record)
            if len(msg) > 1900:
                msg = msg[:1900] + "..."
            with self._lock:
                self.queue.append(msg)
        except Exception:
            self.handleError(record)

    def _worker(self):
        import time
        while not self._stop.is_set():
            time.sleep(3)
            with self._lock:
                if not self.queue:
                    continue
                batch = list(self.queue)
                self.queue.clear()
            for msg in batch[:5]:
                try:
                    requests.post(
                        self.webhook_url,
                        json={"content": f"```{msg}```"},
                        timeout=10,
                    )
                except Exception:
                    pass
                time.sleep(1)

webhook_url = os.environ.get("DISCORD_LOG_WEBHOOK", "")
if webhook_url:
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.WARNING)
    webhook_handler = DiscordWebhookHandler(webhook_url, level=logging.WARNING)
    webhook_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    root_logger.addHandler(webhook_handler)

from bot import client as client1, DISCORD_TOKEN as TOKEN_1
from bot_test import client as client2, DISCORD_TOKEN as TOKEN_2

app = Flask(__name__)

@app.route("/")
def home():
    return "Клофинаторы живы!"

def run_flask():
    app.run(host="0.0.0.0", port=10000)

threading.Thread(target=run_flask, daemon=True).start()

async def main():
    await asyncio.gather(
        client1.start(TOKEN_1),
        client2.start(TOKEN_2),
    )

if __name__ == "__main__":
    asyncio.run(main())
