"""
One-time login helper.

Opens a visible browser (persistent profile) so you can log in to heliyatra.irctc.co.in.
After you log in and can see the date-select page, press Enter here to save the session.
"""

import asyncio
from playwright.async_api import async_playwright

import config

PROFILE_DIR = str(config.PROJECT_DIR / "browser_profile")


async def login():
    print("Opening browser — please log in to HeliYatra...")
    print("After you're logged in AND can see the booking page, come back and press Enter.\n")

    async with async_playwright() as pw:
        # Use persistent context to avoid incognito detection
        context = await pw.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=False,
            viewport={"width": 1280, "height": 900},
        )
        page = context.pages[0] if context.pages else await context.new_page()

        await page.goto("https://www.heliyatra.irctc.co.in/", wait_until="networkidle", timeout=30000)

        input("\n✅ Press Enter after you've logged in and can see the booking page...")

        await context.close()
        print(f"\nBrowser profile saved to {PROFILE_DIR}")
        print("Now run: uv run python main.py --once")


if __name__ == "__main__":
    asyncio.run(login())
