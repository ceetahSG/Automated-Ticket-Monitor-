"""
Bus Ticket Monitor — bdtickets.com
====================================
Checks Sakura Paribahan tickets every few minutes.
Sends a Telegram message to your phone when tickets are available.

SETUP (run once):
    pip install selenium webdriver-manager requests

RUN:
    python ticket_monitor.py
"""

import time
import sys
import webbrowser
import tkinter as tk
from tkinter import messagebox
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# ─────────────────────────────────────────
#  SETTINGS — fill these in
# ─────────────────────────────────────────

URL = "https://bdtickets.com/travel/search/bus/dhaka-to-swarupkathi?journeyDate=2026-05-25&busOperators=Sakura+Paribahan"

CHECK_EVERY_MINUTES = 3

TELEGRAM_TOKEN   = "your_bot_token_here" # from @BotFather
TELEGRAM_CHAT_ID = "your_chat_id_here"   # from @userinfobot 

# ─────────────────────────────────────────


def send_telegram(message):
    """Send a message to your phone via Telegram bot."""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code == 200:
            print("  📱 Telegram notification sent!")
        else:
            print(f"  ⚠️  Telegram error: {response.text}")
    except Exception as e:
        print(f"  ⚠️  Could not send Telegram message: {e}")


def test_telegram():
    """Send a test message to confirm Telegram is working."""
    print("\n  Sending test Telegram message...", end="", flush=True)
    send_telegram(
        "✅ <b>Ticket Monitor Started!</b>\n\n"
        "Route: Dhaka → Barisal\n"
        "Date: 25 May 2026\n"
        "Bus: Sakura Paribahan\n\n"
        "I will notify you the moment tickets are available! 🚌"
    )


def check_telegram_config():
    """Warn user if they forgot to fill in Telegram credentials."""
    if TELEGRAM_TOKEN == "your_bot_token_here" or TELEGRAM_CHAT_ID == "your_chat_id_here":
        print("\n  ⚠️  WARNING: Telegram is not configured!")
        print("     Open ticket_monitor.py and fill in:")
        print("     TELEGRAM_TOKEN   = your token from @BotFather")
        print("     TELEGRAM_CHAT_ID = your ID from @userinfobot")
        print("     Phone notifications will be SKIPPED until you do this.\n")
        return False
    return True


def play_alert_sound():
    try:
        import winsound
        for _ in range(6):
            winsound.Beep(1000, 400)
            time.sleep(0.15)
    except ImportError:
        print("\a\a\a")


def show_popup(message):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    messagebox.showinfo("🚌 Tickets Available!", message)
    root.destroy()


def check_tickets(driver):
    driver.get(URL)
    time.sleep(8)

    page = driver.page_source.lower()

    sold_out_count   = page.count("sold out")
    view_seats_count = page.count("view seats")
    book_now_count   = page.count("book now")

    available_buses = []
    try:
        cards = driver.find_elements(By.XPATH,
            "//*[contains(@class,'trip') or contains(@class,'bus') or contains(@class,'result') or contains(@class,'card')]"
        )
        for card in cards:
            text = card.text.strip()
            if text and "sold out" not in text.lower() and (
                "view seats" in text.lower() or "book now" in text.lower()
            ):
                first_line = text.split("\n")[0][:60]
                if first_line:
                    available_buses.append(first_line)
    except Exception:
        pass

    if book_now_count > 0:
        return True, f"{book_now_count} bus(es) now have 'Book Now'!"

    if view_seats_count > sold_out_count:
        summary = f"{view_seats_count - sold_out_count} bus(es) appear available!"
        if available_buses:
            summary += "\n" + "\n".join(f"  • {b}" for b in available_buses[:3])
        return True, summary

    if sold_out_count == 0 and view_seats_count > 0:
        return True, f"{view_seats_count} bus(es) found with no sold-out status!"

    return False, f"{sold_out_count} sold-out, {view_seats_count} 'View Seats' found"


def start_driver():
    print("  Starting browser (first time downloads driver, may take a minute)...")
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,900")
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    return driver


def main():
    print("=" * 52)
    print("  Bus Ticket Monitor — bdtickets.com")
    print("=" * 52)
    print("  Route  : Dhaka -> Barisal")
    print("  Date   : 25 May 2026")
    print("  Bus    : Sakura Paribahan")
    print(f"  Checks : every {CHECK_EVERY_MINUTES} minute(s)")
    print("  Stop   : Ctrl+C")
    print("=" * 52)

    telegram_ok = check_telegram_config()
    if telegram_ok:
        test_telegram()

    driver = start_driver()
    print("  Browser ready!\n")

    check_number = 0

    try:
        while True:
            check_number += 1
            timestamp = time.strftime("%H:%M:%S")
            print(f"[{timestamp}] Check #{check_number} — loading page...", end="", flush=True)

            try:
                available, summary = check_tickets(driver)

                if available:
                    print(f"\n\n  TICKETS AVAILABLE!")
                    print(f"  {summary}")
                    print("\n  Sending phone notification and opening browser...\n")

                    # 1. Send Telegram message to phone
                    if telegram_ok:
                        send_telegram(
                            "🚨 <b>TICKETS AVAILABLE!</b> 🚨\n\n"
                            f"{summary}\n\n"
                            "👉 Book now before they're gone:\n"
                            f"{URL}"
                        )

                    # 2. Open browser on PC
                    webbrowser.open(URL)

                    # 3. Sound + popup on PC
                    play_alert_sound()
                    show_popup(
                        f"{summary}\n\n"
                        "Telegram notification sent to your phone!\n"
                        "Booking page opened in your browser."
                    )

                    print("  Done! Monitoring stopped.")
                    break

                else:
                    print(f" - Still sold out ({summary})")
                    print(f"     Next check in {CHECK_EVERY_MINUTES} min... (Ctrl+C to stop)")

            except Exception as e:
                print(f"\n  Error: {e}")
                print("     Restarting browser and retrying...")
                try:
                    driver.quit()
                except Exception:
                    pass
                time.sleep(5)
                driver = start_driver()

            time.sleep(CHECK_EVERY_MINUTES * 60)

    except KeyboardInterrupt:
        print("\n\n  Stopped by user.")

    finally:
        try:
            driver.quit()
        except Exception:
            pass
        print("  Browser closed. Goodbye!\n")
        sys.exit(0)


if __name__ == "__main__":
    main()