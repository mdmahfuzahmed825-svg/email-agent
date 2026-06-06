import imaplib
import email
from email.policy import default
import os
import time
import datetime
from email.utils import parsedate_to_datetime
from dotenv import load_dotenv
from agent import EmailAgent

load_dotenv()

def get_unread_emails(limit=20, days=1):
    """Fetch unread emails from the last `days` days, with headers."""
    imap_server = os.getenv("IMAP_SERVER")
    email_addr = os.getenv("EMAIL")
    password = os.getenv("APP_PASSWORD")

    mail = imaplib.IMAP4_SSL(imap_server)
    mail.login(email_addr, password)
    mail.select("INBOX")

    since_date = (datetime.date.today() - datetime.timedelta(days=days)).strftime("%d-%b-%Y")
    result, ids = mail.search(None, f'(UNSEEN SINCE {since_date})')
    all_ids = ids[0].split()
    if not all_ids:
        mail.close()
        mail.logout()
        return []

    emails = []
    for num in all_ids:
        _, msg_data = mail.fetch(num, "(RFC822)")
        raw = msg_data[0][1]
        msg = email.message_from_bytes(raw, policy=default)

        # Extract headers for smart detection
        headers = {}
        for h in ['List-Unsubscribe', 'Precedence', 'Auto-Submitted', 'Feedback-ID']:
            val = msg.get(h)
            if val:
                headers[h] = val

        # Plain text body
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_content()
                    break
        else:
            body = msg.get_content()

        # Date
        date_str = msg.get("Date")
        if date_str:
            try:
                email_date = parsedate_to_datetime(date_str)
            except:
                email_date = datetime.datetime.now()
        else:
            email_date = datetime.datetime.now()

        emails.append({
            "id": num,
            "sender": msg.get("From"),
            "subject": msg.get("Subject"),
            "body": body,
            "headers": headers,
            "date": email_date
        })

    mail.close()
    mail.logout()
    emails.sort(key=lambda x: x["date"], reverse=True)
    return emails[:limit]

def polling_loop(interval=30):
    agent = EmailAgent()
    print(f"📬 Polling every {interval} seconds...")
    last = 0
    while True:
        now = time.time()
        if now - last >= interval:
            last = now
            print("\n🔍 Checking for new emails...")
            emails = get_unread_emails(limit=20, days=2)
            print(f"Found {len(emails)} new emails.")
            for email in emails:
                agent.process_email(email)
            print("✅ Check complete.\n")
        time.sleep(1)

if __name__ == "__main__":
    print("🚀 ULTIMATE EMAIL AGENT (no ML libs, pure Python intelligence)")
    print("Press Ctrl+C to stop.\n")
    try:
        polling_loop(30)
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")