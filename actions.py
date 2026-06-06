import smtplib
from email.message import EmailMessage
import os
import json
import re
import time
from dotenv import load_dotenv

load_dotenv()

# Rate limit cache: sender -> last reply timestamp
_last_reply = {}

def load_templates():
    try:
        with open("templates.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {
            "default": "Hi {name},\n\nThank you for your email about '{subject}'. I'll get back to you soon.\n\nBest regards",
            "meeting": "Hi {name},\n\nThanks for the meeting request. I'll confirm shortly.\n\nBest regards",
            "urgent": "Hi {name},\n\nI've received your urgent message. I'll respond as quickly as possible.\n\nBest regards"
        }

def extract_name(sender):
    match = re.search(r'(.+?) <', sender)
    if match:
        return match.group(1).strip()
    return sender.split('@')[0]

def auto_reply(email):
    # Rate limit: max 1 reply per sender per hour
    sender = email["sender"]
    now = time.time()
    if sender in _last_reply and now - _last_reply[sender] < 3600:
        print(f"⏱️ Rate limit: skipping reply to {sender}")
        return f"Skipped auto-reply to {sender} (rate limit)"
    _last_reply[sender] = now

    templates = load_templates()
    name = extract_name(sender)
    subject = email["subject"]
    text = (subject + " " + email["body"]).lower()

    if "meeting" in text:
        template = templates.get("meeting", templates["default"])
    elif "urgent" in text or "asap" in text:
        template = templates.get("urgent", templates["default"])
    else:
        template = templates.get("default", templates["default"])

    reply_body = template.format(name=name, subject=subject)

    msg = EmailMessage()
    msg.set_content(reply_body)
    msg['Subject'] = f"Re: {subject}"
    msg['From'] = os.getenv("EMAIL")
    msg['To'] = sender

    try:
        with smtplib.SMTP_SSL(os.getenv("SMTP_SERVER"), 465) as server:
            server.login(os.getenv("EMAIL"), os.getenv("APP_PASSWORD"))
            server.send_message(msg)
        return f"Auto-reply sent to {sender}"
    except Exception as e:
        return f"Failed to send auto-reply: {e}"

def notify_user(email):
    # Attempt desktop notification (only if plyer is installed, otherwise just print)
    try:
        from plyer import notification
        notification.notify(
            title="📧 New important email",
            message=f"From: {email['sender']}\nSubject: {email['subject']}",
            timeout=10
        )
        return f"Notified about email from {email['sender']}"
    except ImportError:
        print(f"🔔 NOTIFICATION: {email['sender']} - {email['subject']}")
        return f"Notified (console) about {email['sender']}"

def ignore_email(email):
    return f"Ignored email from {email['sender']}"