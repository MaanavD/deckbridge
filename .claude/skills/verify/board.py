"""Print the live board, then list T3 sessions that should have a key but don't.
Usage: .venv/bin/python3 .claude/skills/verify/board.py   (exit 1 if any are missing or wrong)"""
import asyncio, json, os, sys
from pathlib import Path

import websockets

PORT = os.environ.get("WS_PORT", "8777")
FEED = Path.home() / ".deckbridge/t3code_agents.json"


async def faces():
    async with websockets.connect(f"ws://127.0.0.1:{PORT}") as ws:
        await ws.send(json.dumps({"type": "hello", "role": "renderer", "name": "verify"}))
        while True:
            msg = json.loads(await asyncio.wait_for(ws.recv(), 5))
            if msg["type"] == "state":
                return [f for f in msg["faces"][:10] if f.get("label")]


board = asyncio.run(faces())
for f in board:
    print(f"{f['effect']:8} {f['label'][:48]:48} {f.get('sublabel') or ''}")

paged = any(f["label"].startswith("PAGE") for f in board)
bad, hidden = [], []
for a in json.loads(FEED.read_text())["agents"]:
    if a["status"] not in ("working", "blocked"):
        continue
    name = f"{a['name'][:60]} ({a['status']})"
    key = next((f for f in board if a["name"].startswith(f["label"].strip())), None)
    if not key:
        (hidden if paged else bad).append(name)
    elif (key.get("sublabel") == "NEEDS YOU") != (a["status"] == "blocked"):
        bad.append(f"{name}, but the key says {key.get('sublabel')}")
for x in bad:
    print("WRONG ", x)
for x in hidden:
    print("NOT ON THIS PAGE ", x)
if not bad and not hidden:
    print("every working or waiting T3 session has a key in the right state")
sys.exit(bool(bad))
