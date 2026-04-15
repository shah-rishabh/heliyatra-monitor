import time
import threading
import requests
import config

# Flag to stop the spam loop — set when user sends /stop to bot
_stop_spam = threading.Event()


def send_telegram_message(message: str) -> bool:
    """Send a message via Telegram Bot API. Returns True on success."""
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        print("[NOTIFIER] Telegram credentials not configured — skipping notification")
        return False

    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
    }
    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.ok:
            print("[NOTIFIER] Telegram message sent successfully")
            return True
        else:
            print(f"[NOTIFIER] Telegram API error: {resp.status_code} — {resp.text}")
            return False
    except requests.RequestException as e:
        print(f"[NOTIFIER] Failed to send Telegram message: {e}")
        return False


def _check_for_stop():
    """Poll Telegram for /stop command from user."""
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/getUpdates"
    # Get the latest update_id so we only look at new messages
    try:
        resp = requests.get(url, timeout=10).json()
        if resp.get("result"):
            offset = resp["result"][-1]["update_id"] + 1
        else:
            offset = 0
    except Exception:
        offset = 0

    while not _stop_spam.is_set():
        try:
            resp = requests.get(url, params={"offset": offset, "timeout": 5}, timeout=15).json()
            for update in resp.get("result", []):
                offset = update["update_id"] + 1
                text = update.get("message", {}).get("text", "").strip().lower()
                if text == "/stop":
                    print("[NOTIFIER] Received /stop — stopping alert spam")
                    _stop_spam.set()
                    send_telegram_message("✅ Alert stopped. Monitoring continues silently.")
                    return
        except Exception:
            pass
        time.sleep(2)


def send_availability_alert(details: str = ""):
    """Send repeated alerts every 30s until user sends /stop to the bot."""
    _stop_spam.clear()

    # Start listener for /stop command in background
    stop_thread = threading.Thread(target=_check_for_stop, daemon=True)
    stop_thread.start()

    message = (
        "🚨🚨🚨 *KEDARNATH HELI YATRA — SLOTS AVAILABLE!* 🚨🚨🚨\n\n"
        f"📅 Date: {config.TARGET_DATE}\n"
        f"📍 Helipad: {config.TARGET_HELIPAD}\n"
        f"🎯 Destination: {config.TARGET_DESTINATION}\n"
        f"\n🔗 *BOOK NOW:* {config.HELIYATRA_URL}\n"
        "\n_Reply /stop to silence this alert_"
    )

    count = 0
    while not _stop_spam.is_set():
        count += 1
        send_telegram_message(f"🔔 Alert #{count}\n\n{message}")
        # Wait 5 seconds, but check stop flag every second
        for _ in range(5):
            if _stop_spam.is_set():
                break
            time.sleep(1)

    print(f"[NOTIFIER] Alert loop ended after {count} messages")


def send_test_message():
    """Send a test message to verify Telegram setup."""
    send_telegram_message(
        "✅ *HeliYatra Monitor — Test Message*\n\n"
        "Your Telegram notifications are working!\n"
        f"Monitoring: {config.TARGET_HELIPAD} → {config.TARGET_DESTINATION} on {config.TARGET_DATE}"
    )
