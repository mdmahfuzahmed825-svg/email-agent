from classifier import classify_email
from decision_engine import decide_action
from actions import auto_reply, notify_user, ignore_email
from memory import load_memory, update_memory
import datetime

class EmailAgent:
    def __init__(self):
        self.memory = load_memory()

    def process_email(self, email):
        print(f"\n--- Processing email from {email['sender']} ---")

        category = classify_email(email)
        decision = decide_action(email, category, self.memory)

        print(f"Category: {category}")
        print(f"Decision: {decision}")

        results = []
        for act in decision:
            if act == "auto_reply":
                results.append(auto_reply(email))
            elif act == "notify":
                results.append(notify_user(email))
            elif act == "ignore":
                results.append(ignore_email(email))
        result_str = " | ".join(results)
        print(result_str)

        # Log decision
        with open("decision_log.txt", "a", encoding="utf-8") as log:
            log.write(f"{datetime.datetime.now()} | {email['sender']} | {category} -> {decision} | {email['subject']}\n")

        # (Feedback will be handled separately – e.g., via a simple CLI script)
        return result_str

    def correct(self, sender, correct_action):
        """Manually correct a sender's action (called from CLI or external script)."""
        update_memory(sender, correct_action, category=None, correct=True)
        print(f"Memory updated: {sender} → {correct_action}")