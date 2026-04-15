import asyncio
from playwright.async_api import async_playwright

import config

PROFILE_DIR = str(config.PROJECT_DIR / "browser_profile")


async def check_availability() -> dict:
    """
    Opens the date-select page using the saved browser profile
    and checks for "No Slots Available" text.
    """
    result = {"available": False, "details": "", "error": None}

    if not (config.PROJECT_DIR / "browser_profile").exists():
        result["error"] = "No browser profile. Run: uv run python login.py"
        return result

    async with async_playwright() as pw:
        context = await pw.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=False,
            viewport={"width": 1280, "height": 900},
            args=["--disable-blink-features=AutomationControlled"],
        )
        page = context.pages[0] if context.pages else await context.new_page()
        await page.add_init_script(
            'Object.defineProperty(navigator, "webdriver", {get: () => undefined})'
        )

        try:
            print("[CHECKER] Loading date-select page...")
            await page.goto(config.DATE_SELECT_URL, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(5000)

            current_url = page.url

            if "/auth" in current_url:
                result["error"] = "Session expired. Run: uv run python login.py"
                await context.close()
                return result

            page_text = await page.inner_text("body")
            text_lower = page_text.lower()
            print(f"[CHECKER] Page text: {page_text[:200]}")

            if "application error" in text_lower or "incognito" in text_lower:
                result["error"] = f"Page error: {page_text[:200]}"
            elif "no slots available" in text_lower:
                result["available"] = False
                result["details"] = "No Slots Available"
            else:
                result["available"] = True
                result["details"] = f"Slots may be open! Page: {page_text[:300]}"

            print(f"[CHECKER] Available: {result['available']}")

        except Exception as e:
            result["error"] = str(e)
            print(f"[CHECKER] Error: {e}")
        finally:
            await context.close()

    return result


if __name__ == "__main__":
    r = asyncio.run(check_availability())
    print(f"\n{'='*50}")
    print(f"Available: {r['available']}")
    print(f"Details:   {r['details']}")
    if r["error"]:
        print(f"Error:     {r['error']}")
