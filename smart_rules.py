import re
from email.utils import parseaddr

def is_personal_sender(sender):
    """Check if sender looks like a real person (has a name, not just 'noreply')."""
    name, addr = parseaddr(sender)
    name = name.strip()
    addr = addr.lower()
    # Promotional patterns
    promo_patterns = ['noreply', 'no-reply', 'newsletter', 'updates', 'notifications', 'mailer', 'digest']
    if any(p in addr for p in promo_patterns):
        return False
    if not name:
        # If no name, check if email is from common free/personal domains
        personal_domains = ['gmail.com', 'outlook.com', 'yahoo.com', 'protonmail.com', 'icloud.com', 'me.com']
        if any(addr.endswith(d) for d in personal_domains):
            return True
        return False
    # If name exists and not obviously fake, consider personal
    return True

def has_question(email):
    """Detect if email contains a question."""
    body = email['body'].lower()
    if '?' in body:
        return True
    question_phrases = [
        'please let me know', 'could you', 'would you', 'can you', 'any update',
        'do you', 'are you', 'is it possible', 'what about', 'how about'
    ]
    return any(phrase in body for phrase in question_phrases)

def urgency_score(email):
    """Return urgency score (0-10) based on keywords and patterns."""
    text = (email['subject'] + ' ' + email['body']).lower()
    score = 0
    urgent_words = {
        'asap': 3, 'urgent': 3, 'immediately': 3, 'deadline': 2,
        'critical': 3, 'emergency': 3, 'today': 1, 'tonight': 1,
        'by tomorrow': 2, 'as soon as possible': 3, 'help': 1
    }
    for word, val in urgent_words.items():
        if word in text:
            score += val
    # Check for all caps in subject (often urgency)
    if email['subject'].isupper() and len(email['subject']) > 5:
        score += 2
    # Exclamation marks
    if email['subject'].count('!') >= 2:
        score += 1
    return min(score, 10)

def is_meeting_request(email):
    """Check if email is a meeting/call invite."""
    text = (email['subject'] + ' ' + email['body']).lower()
    meeting_indicators = ['meeting', 'call', 'zoom', 'teams', 'google meet', 'skype', 'calendar', 'invite', 'webinar']
    return any(ind in text for ind in meeting_indicators)

def is_promotional(email):
    """Detect promotional/newsletter emails using headers & body patterns."""
    headers = email.get('headers', {})
    # Header-based detection (reliable)
    if headers.get('List-Unsubscribe'):
        return True
    if headers.get('Precedence') == 'bulk':
        return True
    if headers.get('Auto-Submitted') and headers['Auto-Submitted'] != 'no':
        return True
    if headers.get('Feedback-ID'):   # used by Facebook, Instagram, etc.
        return True
    # Body patterns (strong indicators)
    body = email['body'].lower()
    promo_phrases = [
        'unsubscribe', 'click here to unsubscribe', 'manage preferences',
        'view this email online', 'you are receiving this because',
        'if you do not wish to receive', 'update your email preferences',
        'why did i get this?', 'sent from a mailchimp', 'powered by sendgrid',
        'newsletter', 'weekly digest', 'promotional offer'
    ]
    if any(phrase in body for phrase in promo_phrases):
        return True
    return False

def decide_smart(email, memory_rules):
    """Main decision function – returns list of actions."""
    sender = email['sender']
    
    # 1. Memory overrides (from your corrections)
    if sender in memory_rules:
        return [memory_rules[sender]]
    
    # 2. Promotional / spam detection
    if is_promotional(email):
        return ['ignore']
    
    # 3. Meeting request → notify + auto_reply
    if is_meeting_request(email):
        return ['notify', 'auto_reply']
    
    # 4. Urgency scoring
    urgency = urgency_score(email)
    is_urgent = urgency >= 5
    
    # 5. Personal sender & question detection
    personal = is_personal_sender(sender)
    has_q = has_question(email)
    
    # Decision matrix
    if is_urgent:
        # Urgent always gets notify + auto_reply
        return ['notify', 'auto_reply']
    elif personal and has_q:
        # Personal email with question → auto_reply (add notify if moderately urgent)
        if urgency >= 3:
            return ['notify', 'auto_reply']
        else:
            return ['auto_reply']
    elif personal and not has_q:
        # Personal but no question → just auto_reply
        return ['auto_reply']
    else:
        # Unknown or low value → ignore
        return ['ignore']