import imaplib
import os
from dotenv import load_dotenv

load_dotenv()
mail = imaplib.IMAP4_SSL(os.getenv("IMAP_SERVER"))
mail.login(os.getenv("EMAIL"), os.getenv("APP_PASSWORD"))
print("✅ Connected!")
mail.logout()