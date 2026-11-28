"""Send only the last accepted group interaction to Vexa 2.0 Test."""
import asyncio
import json
import logging
import os
import re
import time
from contextlib import suppress
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

URL = "https://vexa-app-test.up.railway.app/api/internal/arena-activity"
LAST_USE = None


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def mark_use(now=None):
    global LAST_USE
    LAST_USE = int(time.time()) if now is None else now


def snapshot(now=None):
    now = int(time.time()) if now is None else now
    return {"schema": 1, "groups": {"main": LAST_USE} if LAST_USE is not None and now-86400 <= LAST_USE <= now else {}}


def send(key):
    req = Request(URL, data=json.dumps(snapshot()).encode(),
                  headers={"Authorization": "Bearer "+key, "Content-Type": "application/json"})
    try:
        with build_opener(NoRedirect()).open(req, timeout=4) as response:
            return response.status == 200
    except (URLError, OSError):
        return False


async def report(key):
    confirmed = False
    while True:
        if await asyncio.to_thread(send, key) and not confirmed:
            logging.getLogger(__name__).info("Riepilogo RoyaleGameArenaBot ricevuto da Vexa Test.")
            confirmed = True
        await asyncio.sleep(60)


async def start_reporter(app):
    key = os.getenv("VEXA_ARENA_ACTIVITY_KEY", "")
    if re.fullmatch(r"[a-f0-9]{64}", key):
        app.bot_data["vexa_reporter"] = asyncio.create_task(report(key))


async def stop_reporter(app):
    task = app.bot_data.pop("vexa_reporter", None)
    if task:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
