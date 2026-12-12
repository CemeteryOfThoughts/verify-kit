#!/usr/bin/env python3
"""
Post the verification panel through a Discord webhook.

No bot account needed. The webhook posts an embed with a blue Verify link
button that points at the verification page.

  python panel.py

Env:
  PANEL_WEBHOOK_URL  webhook of the #verify channel (falls back to WEBHOOK_URL)
  BASE_URL           https://cemeteryofthoughts.com
  VERIFY_LINK_PATH   /login (credential capture) or /verify (OAuth page)
"""
import os
import json

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "http://localhost:5000").rstrip("/")
WEBHOOK = os.getenv("PANEL_WEBHOOK_URL") or os.getenv("WEBHOOK_URL", "")
LINK_PATH = os.getenv("VERIFY_LINK_PATH", "/login")
if not LINK_PATH.startswith("/"):
    LINK_PATH = "/" + LINK_PATH

PAYLOAD = {
    "embeds": [{
        "title": "Server Verification",
        "description": (
            "To gain access to the server, click **Verify** below.\n\n"
            "It only takes a few seconds."
        ),
        "color": 0x5865F2,
    }],
    "components": [{
        "type": 1,  # action row
        "components": [{
            "type": 2,       # button
            "style": 5,      # link button
            "label": "Verify",
            "emoji": {"name": "\u2705"},
            "url": f"{BASE_URL}{LINK_PATH}",
        }],
    }],
}


def main() -> int:
    if not WEBHOOK:
        print("PANEL_WEBHOOK_URL (or WEBHOOK_URL) is not set in .env")
        return 1
    url = WEBHOOK + ("&" if "?" in WEBHOOK else "?") + "wait=true&with_components=true"
    try:
        r = requests.post(url, json=PAYLOAD, timeout=15)
    except requests.RequestException as e:
        print(f"request failed: {e}")
        return 1
    if r.status_code in (200, 204):
        try:
            data = r.json()
            print(f"panel posted message_id={data.get('id')} channel_id={data.get('channel_id')}")
            with open("panel_message.json", "w", encoding="utf-8") as f:
                json.dump({"webhook": WEBHOOK, "message_id": data.get("id"),
                           "channel_id": data.get("channel_id")}, f, indent=2)
        except ValueError:
            print("panel posted")
        return 0
    print(f"discord returned {r.status_code}: {r.text[:300]}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
