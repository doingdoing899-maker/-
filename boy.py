import os
import json
import time
import urllib.request
import urllib.parse

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
APP_URL = "https://doingdoing899-maker.github.io/learn-chinese/"  # ប្តូរទៅ link របស់អ្នក

API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"


def tg_request(method, payload=None):
    url = f"{API_URL}/{method}"
    if payload is None:
        with urllib.request.urlopen(url, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8"))
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_mini_app_button(chat_id, first_name=""):
    greeting = f"សួស្តី {first_name}!" if first_name else "សួស្តី!"
    text = (
        f"{greeting} 🇨🇳\n"
        "សូមស្វាគមន៍មកកាន់កម្មវិធី **រៀនភាសាចិន**\n"
        "ចុចប៊ូតុងខាងក្រោមដើម្បីបើក Mini App រៀនពាក្យ សន្ទនា ហាត់និយាយ និងតុងទាំង ៤៖"
    )
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
        "reply_markup": {
            "inline_keyboard": [
                [
                    {
                        "text": "🇨🇳 បើកកម្មវិធី រៀនភាសាចិន",
                        "web_app": {"url": APP_URL},
                    }
                ]
            ]
        },
    }
    tg_request("sendMessage", payload)


def main():
    if not BOT_TOKEN:
        raise RuntimeError("Missing BOT_TOKEN environment variable")

    offset = None
    while True:
        try:
            params = {"timeout": 25, "allowed_updates": ["message"]}
            if offset is not None:
                params["offset"] = offset
            query = urllib.parse.urlencode(
                {
                    "timeout": 25,
                    "allowed_updates": json.dumps(["message"]),
                    **({"offset": offset} if offset is not None else {}),
                }
            )
            res = tg_request(f"getUpdates?{query}")
            for item in res.get("result", []):
                offset = item["update_id"] + 1
                msg = item.get("message") or {}
                txt = (msg.get("text") or "").strip()
                chat = msg.get("chat") or {}
                chat_id = chat.get("id")
                first_name = (msg.get("from") or {}).get("first_name", "")
                if chat_id and txt.startswith("/start"):
                    send_mini_app_button(chat_id, first_name)
        except Exception as e:
            print("Loop error:", e)
            time.sleep(3)


if __name__ == "__main__":
    main()
