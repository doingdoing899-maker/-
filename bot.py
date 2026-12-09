import json
import os
import sys
import time
import urllib.parse
import urllib.request

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
APP_URL = os.environ.get("APP_URL", "https://doingdoing899-maker.github.io/learn-chinese/").strip()

API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"


def tg_call(method: str, payload: dict | None = None, query: dict | None = None, timeout: int = 35) -> dict:
    url = f"{API_BASE}/{method}"
    if query:
        url = f"{url}?{urllib.parse.urlencode(query)}"

    if payload is None:
        req = urllib.request.Request(url, method="GET")
    else:
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw)


def send_start_menu(chat_id: int, first_name: str = "") -> None:
    name_part = f" {first_name}" if first_name else ""
    text = (
        f"សួស្តី{name_part}! 🇨🇳\n\n"
        "សូមស្វាគមន៍មកកាន់កម្មវិធី **រៀនភាសាចិន** (Mini App)\n"
        "ចុចប៊ូតុងខាងក្រោមដើម្បីបើកកម្មវិធីរៀនពាក្យ សន្ទនាប្រចាំថ្ងៃ "
        "ហាត់និយាយ & ដាក់ពិន្ទុ ស្រៈ-ព្យញ្ជនៈ តុងទាំង ៤ និងលំហាត់៖"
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
                ],
                [
                    {
                        "text": "ℹ️ របៀបប្រើ & សំឡេង",
                        "callback_data": "help_info",
                    }
                ],
            ]
        },
    }
    tg_call("sendMessage", payload=payload, timeout=20)


def answer_callback_help(callback_query_id: str, chat_id: int) -> None:
    try:
        tg_call(
            "answerCallbackQuery",
            payload={"callback_query_id": callback_query_id},
            timeout=15,
        )
    except Exception:
        pass

    help_text = (
        "📌 **គន្លឹះប្រើប្រាស់ Mini App រៀនភាសាចិន**\n"
        "• ចុចប៊ូតុង **🇨🇳 បើកកម្មវិធី រៀនភាសាចិន** ដើម្បីចូលរៀនភ្លាមៗ។\n"
        "• ក្នុងផ្ទាំង **ហាត់និយាយ** ចុចមីក្រូហ្វូន ហើយអនុញ្ញាតសិទ្ធិ Microphone (Allow) ដើម្បីចាប់សំឡេង និងដាក់ពិន្ទុ។\n"
        "• ប្រើ `/start` ម្តងទៀតគ្រប់ពេលដើម្បីបង្ហាញប៊ូតុង Mini App។"
    )
    tg_call(
        "sendMessage",
        payload={
            "chat_id": chat_id,
            "text": help_text,
            "parse_mode": "Markdown",
            "reply_markup": {
                "inline_keyboard": [
                    [
                        {
                            "text": "🇨🇳 បើក Mini App ឥឡូវនេះ",
                            "web_app": {"url": APP_URL},
                        }
                    ]
                ]
            },
        },
        timeout=20,
    )


def clear_webhook_if_needed() -> None:
    try:
        tg_call("deleteWebhook", payload={"drop_pending_updates": False}, timeout=15)
    except Exception as e:
        print("deleteWebhook warning:", e, flush=True)


def run_polling() -> None:
    if not BOT_TOKEN:
        print("ERROR: BOT_TOKEN environment variable is missing.", file=sys.stderr, flush=True)
        sys.exit(1)

    if not APP_URL.startswith("https://"):
        print("ERROR: APP_URL must start with https://", file=sys.stderr, flush=True)
        sys.exit(1)

    print("Starting Telegram Mini App Bot...", flush=True)
    clear_webhook_if_needed()

    offset = None
    while True:
        try:
            query = {
                "timeout": 25,
                "allowed_updates": json.dumps(["message", "callback_query"]),
            }
            if offset is not None:
                query["offset"] = offset

            data = tg_call("getUpdates", query=query, timeout=35)
            if not data.get("ok"):
                print("Telegram API not ok:", data, flush=True)
                time.sleep(3)
                continue

            for upd in data.get("result", []):
                offset = upd["update_id"] + 1

                msg = upd.get("message")
                if msg:
                    chat_id = (msg.get("chat") or {}).get("id")
                    first_name = (msg.get("from") or {}).get("first_name", "")
                    text = (msg.get("text") or "").strip()
                    if chat_id and text.startswith("/start"):
                        send_start_menu(chat_id, first_name)
                    continue

                cq = upd.get("callback_query")
                if cq:
                    cq_id = cq.get("id")
                    cb_data = cq.get("data")
                    chat_id = ((cq.get("message") or {}).get("chat") or {}).get("id")
                    if cq_id and chat_id and cb_data == "help_info":
                        answer_callback_help(cq_id, chat_id)

        except KeyboardInterrupt:
            print("Bot stopped.", flush=True)
            break
        except Exception as exc:
            print("Polling error:", exc, flush=True)
            time.sleep(3)


if __name__ == "__main__":
    run_polling()
