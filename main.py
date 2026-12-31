import asyncio
import threading
from flask import Flask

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
