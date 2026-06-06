def print_email(email):
    print(f"""
From: {email['sender']}
Subject: {email['subject']}
Body: {email['body']}
""")