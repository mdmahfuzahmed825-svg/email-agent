import time
import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Silent hours (default 22:00 to 08:00) – read from .env
try:
    SILENT_START = int(os.getenv("SILENT_HOURS_START", 22))
    SILENT_END = int(os.getenv("SILENT_HOURS_END", 8))
except:
    SILENT_START = 22
    SILENT_END = 8

def is_silent_hours():
    """Return True if current local time is within silent window."""
    now = datetime.datetime.now()
    hour = now.hour
    if SILENT_START > SILENT_END:
        return hour >= SILENT_START or hour < SILENT_END
    else:
        return SILENT_START <= hour < SILENT_END

def is_reply_thread(email, memory):
    """Detect if this email is a reply to a previous email we already answered."""
    subject = email.get("subject", "").lower()
    if subject.startswith(("re:", "fwd:")):
        sender = email["sender"]
        mem = memory.get(sender, {})
        last_seen = mem.get("last_seen", 0)
        # If we answered this sender in the last 24h, it's a thread
        if last_seen and (time.time() - last_seen) < 86400:
            return True
    return False

def should_notify_during_silent(category):
    """Override for truly urgent messages (e.g., 'urgent' category)."""
    return category == "urgent"

def decide_action(email, category, memory_rules):
    sender = email["sender"]
    mem = memory_rules.get(sender, {})

    # 1. High‑confidence memory overrides everything
    if mem.get("confidence", 0) >= 0.7:
        action = mem.get("action")
        if action:
            # Still respect silent hours for notification (unless urgent category)
            if action == "notify" and is_silent_hours() and category != "urgent":
                return ["ignore"]   # no notification at night
            return [action]

    # 2. Avoid reply loops
    if is_reply_thread(email, memory_rules):
        return ["ignore"]

    # 3. Spam / promotional – ignore
    if category in ["spam", "promotional"]:
        return ["ignore"]

    # 4. Urgent – always send auto_reply; notify only if not silent or emergency override
    if category == "urgent":
        if is_silent_hours():
            return ["auto_reply"]        # only reply, no popup
        else:
            return ["notify", "auto_reply"]

    # 5. Meeting request – same as urgent but lower priority for night
    if category == "meeting":
        if is_silent_hours():
            return ["auto_reply"]
        else:
            return ["notify", "auto_reply"]

    # 6. Personal email – reply always; notify only if it's a long email (>100 chars) and not silent
    if category == "personal":
        actions = ["auto_reply"]
        if not is_silent_hours() and len(email.get("body", "")) > 100:
            actions.insert(0, "notify")
        return actions

    # 7. Normal – just auto_reply
    return ["auto_reply"]