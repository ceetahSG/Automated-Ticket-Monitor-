# 🚌 Bus Ticket Monitor

A Python script that automatically checks a bus ticket booking website and alerts you the moment tickets become available — on your PC and on your phone via Telegram.

Built out of frustration of manually checking for Eid bus tickets that were blocked by bus companies and released slowly without any notification.

---

## The Problem

During Eid season in Bangladesh, bus companies publish their tickets online but block all the seats. They release seats slowly over time. There is no alert system. You have to keep opening the website, filtering by route and bus company, and checking manually — over and over again.

This script does that job for you automatically.

---

## What It Does

- Opens the booking website silently every few minutes (no browser window pops up)
- Checks if any seat has changed from **Sold Out** to available
- The moment a ticket is available, it:
  - 🔔 Sends a **Telegram message to your phone**
  - 🔊 Plays a **beep sound** on your PC
  - 💬 Shows a **popup notification** on your PC
  - 🌐 **Opens the booking page** in your browser automatically
- If still sold out, waits and checks again

---

## Requirements

- Windows PC (Mac/Linux also works with minor changes)
- Python 3.8 or above
- Google Chrome installed
- Telegram app on your phone

---

## Setup

### Step 1 — Install Python

Download from [python.org](https://python.org) and install.
During install, make sure to check **"Add Python to PATH"**.

### Step 2 — Download the script

Download `ticket_monitor.py` from this repo and put it in any folder.

### Step 3 — Install required libraries

Open terminal or command prompt and run:

```bash
pip install selenium webdriver-manager requests
```

### Step 4 — Set up Telegram Bot (free, takes 5 minutes)

This is how you get notifications on your phone.

1. Open Telegram → search **@BotFather** → tap Start
2. Send `/newbot` → follow the steps → copy the **token** it gives you
3. Search **@userinfobot** → tap Start → copy the **Id** number it shows

### Step 5 — Configure the script

Open `ticket_monitor.py` and edit the settings at the top:

```python
# The URL from your booking site search results page
URL = "https://bdtickets.com/travel/search/bus/dhaka-to-barisal?journeyDate=2026-05-25&busOperators=Sakura+Paribahan"

# How often to check (in minutes)
CHECK_EVERY_MINUTES = 3

# Your Telegram bot token from @BotFather
TELEGRAM_TOKEN = "paste_your_token_here"

# Your chat ID from @userinfobot
TELEGRAM_CHAT_ID = "paste_your_id_here"
```

**How to get your booking URL:**
1. Go to your booking website (e.g. bdtickets.com or shohoz.com)
2. Search for your route, date, and bus company
3. Copy the full URL from your browser address bar
4. Paste it as the `URL` value above

---

## Run

```bash
python ticket_monitor.py
```

When it starts, it sends a test message to your Telegram so you know everything is connected. Then it starts checking automatically.

```
====================================================
  Bus Ticket Monitor — bdtickets.com
====================================================
  Route  : Dhaka -> Barisal
  Date   : 25 May 2026
  Bus    : Sakura Paribahan
  Checks : every 3 minutes
====================================================

  Sending test Telegram message... 📱 Telegram notification sent!
  Browser ready!

[14:35:00] Check #1 — loading page... - Still sold out (12 sold-out, 12 'View Seats' found)
[14:38:00] Check #2 — loading page... - Still sold out (12 sold-out, 12 'View Seats' found)
[14:41:00] Check #3 — loading page... TICKETS AVAILABLE!
```

Press **Ctrl+C** anytime to stop.

---

## Adapting for Other Websites

This script was built for bdtickets.com but can work on other booking sites too.

The detection logic is in the `check_tickets()` function. It looks for these keywords in the page:
- `"sold out"` — to count unavailable seats
- `"view seats"` — to count listed buses
- `"book now"` — to detect available seats

If your booking site uses different words (like "বিক্রি হয়ে গেছে" or "No Seats"), update these strings inside `check_tickets()`:

```python
sold_out_count   = page.count("sold out")      # change this
view_seats_count = page.count("view seats")    # change this
book_now_count   = page.count("book now")      # change this
```

---

## Common Issues

**"npm not found" or "python not found"**
→ Python is not installed or not added to PATH. Reinstall from python.org and check "Add to PATH".

**Chrome driver error on first run**
→ Normal. `webdriver-manager` downloads the correct driver automatically. Wait for it to finish.

**Telegram message not arriving**
→ Make sure you started a chat with your bot first (send it any message on Telegram before running the script).

**Script crashes during check**
→ The script auto-restarts the browser on errors. If it keeps crashing, increase the `time.sleep(8)` value inside `check_tickets()` to give the page more time to load.

**Page loads but no results found**
→ The website might need longer to load. Try increasing `time.sleep(8)` to `time.sleep(12)`.

---

## Tech Used

| Tool | Purpose |
|------|---------|
| Python | Core language |
| Selenium | Controls Chrome browser to load JS-rendered pages |
| WebDriver Manager | Auto-downloads the correct Chrome driver |
| Requests | Sends Telegram API calls |
| Tkinter | Shows desktop popup (built into Python) |
| Telegram Bot API | Free phone notifications |

---

## Security Note

Do not share your `ticket_monitor.py` file publicly after filling in your Telegram token and chat ID. Anyone with your token can send messages through your bot. If you want to share the file, clear out the token and chat ID values first.

---

## Contributing

If you adapt this for another booking site or add new features, feel free to open a pull request. Some ideas:

- Support for multiple routes at once
- Daily schedule (only check between certain hours)
- WhatsApp notification support
- Auto-fill and book the ticket

---

## License

MIT — free to use, modify, and share.

---

Built by someone who was tired of checking manually. If this saved your time too, consider giving it a ⭐
