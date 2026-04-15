import asyncio
import sys
from datetime import datetime

import config
from checker import check_availability
from notifier import send_availability_alert, send_telegram_message, send_test_message


def log(msg: str):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}")


async def monitor():
    log("=" * 50)
    log("HeliYatra Availability Monitor")
    log(f"Target: {config.TARGET_HELIPAD} → {config.TARGET_DESTINATION}")
    log(f"Date:   {config.TARGET_DATE}")
    log(f"Check interval: {config.CHECK_INTERVAL}s ({config.CHECK_INTERVAL // 60}m)")
    log("=" * 50)

    if config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID:
        log("Sending test Telegram notification...")
        send_test_message()
    else:
        log("WARNING: Telegram not configured. Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env")
        log("Continuing in console-only mode...")

    check_count = 0
    while True:
        check_count += 1
        log(f"--- Check #{check_count} ---")

        result = await check_availability()

        if result["error"]:
            log(f"Error: {result['error']}")
            if "expired" in result["error"].lower() or "cookie" in result["error"].lower():
                log("⚠️  Update HELIYATRA_AUTH_COOKIE in .env with a fresh cookie.")
                send_telegram_message("⚠️ HeliYatra cookie expired. Update HELIYATRA_AUTH_COOKIE in .env.")
            log(f"Will retry in {config.CHECK_INTERVAL}s...")
        elif result["available"]:
            log("🚁 SLOTS AVAILABLE! Sending notification...")
            send_availability_alert(result["details"])
            log("Notification sent! Continuing to monitor...")
        else:
            log(f"No slots available. {result['details'][:100]}")

        log(f"Next check in {config.CHECK_INTERVAL}s...")
        await asyncio.sleep(config.CHECK_INTERVAL)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--test-telegram":
        log("Testing Telegram notification...")
        send_test_message()
        return

    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        log("Running single check...")
        result = asyncio.run(check_availability())
        log(f"Available: {result['available']}")
        log(f"Details: {result['details']}")
        if result["error"]:
            log(f"Error: {result['error']}")
        return

    asyncio.run(monitor())


if __name__ == "__main__":
    main()
