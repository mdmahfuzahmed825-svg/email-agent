import re
from email.utils import parseaddr
from datetime import datetime

# ------------------------------------------------------------------
# Helper: extract display name
# ------------------------------------------------------------------
def extract_name(sender):
    name, addr = parseaddr(sender)
    return name.strip() if name else addr.split('@')[0]

# ------------------------------------------------------------------
# 1. Sender reputation (personal vs bulk)
# ------------------------------------------------------------------
def is_personal_sender(sender):
    """True if sender looks like a real person."""
    name, addr = parseaddr(sender)
    addr = addr.lower()
    # Bulk patterns (system emails)
    bulk_patterns = [
        'noreply', 'no-reply', 'newsletter', 'updates', 'notifications',
        'mailer', 'digest', 'alert', 'service', 'support@', 'admin@'
    ]
    if any(p in addr for p in bulk_patterns):
        return False
    # Personal domains (free email providers)
    personal_domains = [
        'gmail.com', 'outlook.com', 'hotmail.com', 'yahoo.com',
        'protonmail.com', 'icloud.com', 'me.com', 'mail.com', 'aol.com'
    ]
    if any(addr.endswith(d) for d in personal_domains):
        return True
    # If there's a proper name (e.g., "John Doe"), treat as personal
    if name and len(name) > 1 and not re.match(r'^[\w\.-]+@[\w\.-]+$', name):
        return True
    return False

# ------------------------------------------------------------------
# 2. Question detection
# ------------------------------------------------------------------
def has_question(text):
    """Return True if the text asks a direct question."""
    if '?' in text:
        return True
    question_phrases = [
        'please let me know', 'could you', 'would you', 'can you',
        'any update', 'do you', 'are you', 'is it possible',
        'what about', 'how about', 'i need your help', 'can you please',
        'let me know your thoughts', 'what do you think', 'could you please'
    ]
    return any(phrase in text for phrase in question_phrases)

# ------------------------------------------------------------------
# 3. Urgency scoring (0‑10)
# ------------------------------------------------------------------
def urgency_score(email):
    text = (email['subject'] + ' ' + email['body']).lower()
    score = 0
    urgent_words = {
        'asap': 3, 'urgent': 3, 'immediately': 3, 'deadline': 2,
        'critical': 3, 'emergency': 3, 'today': 1, 'tonight': 1,
        'by tomorrow': 2, 'as soon as possible': 3, 'help': 1,
        'important': 1, 'time sensitive': 2, 'fire': 2
    }
    for word, val in urgent_words.items():
        if word in text:
            score += val
    # All caps subject (short but loud)
    subj = email['subject']
    if subj.isupper() and 5 <= len(subj) <= 100:
        score += 2
    # Multiple exclamation marks
    if subj.count('!') >= 2:
        score += 1
    return min(score, 10)

# ------------------------------------------------------------------
# 4. Meeting / call detection
# ------------------------------------------------------------------
def is_meeting_request(email):
    text = (email['subject'] + ' ' + email['body']).lower()
    meeting_indicators = [
        'meeting', 'call', 'zoom', 'teams', 'google meet', 'skype',
        'calendar', 'invite', 'webinar', 'appointment', 'schedule',
        'let\'s connect', 'hop on a call'
    ]
    return any(ind in text for ind in meeting_indicators)

# ------------------------------------------------------------------
# 5. Promotional / newsletter detection (headers + body)
# ------------------------------------------------------------------
def is_promotional(email):
    headers = email.get('headers', {})
    # Strong header signals
    if headers.get('List-Unsubscribe'):
        return True
    if headers.get('Precedence') == 'bulk':
        return True
    if headers.get('Auto-Submitted') and headers['Auto-Submitted'] != 'no':
        return True
    if headers.get('Feedback-ID'):          # used by social media
        return True
    # Body patterns
    body = email['body'].lower()
    promo_phrases = [
        'unsubscribe', 'click here to unsubscribe', 'manage preferences',
        'view this email online', 'you are receiving this because',
        'if you do not wish to receive', 'update your email preferences',
        'why did i get this?', 'newsletter', 'weekly digest',
        'promotional offer', 'marketing email', 'special offer', 'discount code'
    ]
    if any(phrase in body for phrase in promo_phrases):
        return True
    # Sender patterns
    sender = email['sender'].lower()
    if any(p in sender for p in ['noreply', 'no-reply', 'newsletter', 'digest', 'mailer']):
        return True
    return False

# ------------------------------------------------------------------
# 6. Spam detection (aggressive but not over‑blocking)
# ------------------------------------------------------------------
def is_spam(email):
    text = (email['subject'] + ' ' + email['body']).lower()
    spam_keywords = [
        'viagra', 'casino', 'lottery', 'winner', 'million dollars',
        'bitcoin', 'crypto', 'earn money fast', 'no credit check',
        'loan approved', 'you are a winner', 'claim your prize',
        'replica watches', 'nigerian prince', 'free money', 'dear winner'
    ]
    if any(kw in text for kw in spam_keywords):
        return True
    return False

# ------------------------------------------------------------------
# 7. Main classifier – returns one of:
#    urgent, meeting, personal, promotional, spam, normal
# ------------------------------------------------------------------
def classify_email(email):
    # Spam (highest priority)
    if is_spam(email):
        return 'spam'
    # Promotional
    if is_promotional(email):
        return 'promotional'
    # Urgent (score >= 5)
    if urgency_score(email) >= 5:
        return 'urgent'
    # Meeting
    if is_meeting_request(email):
        return 'meeting'
    # Personal vs normal
    personal = is_personal_sender(email['sender'])
    has_q = has_question(email['body'] + ' ' + email['subject'])
    if personal:
        if has_q or urgency_score(email) >= 2:
            return 'personal'
        else:
            return 'normal'
    else:
        return 'normal'