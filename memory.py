import json
import time
import os

MEMORY_FILE = "data/memory.json"

def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_memory(memory):
    os.makedirs("data", exist_ok=True)
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)

def update_memory(sender, action, category=None, correct=True):
    """
    Update memory entry for sender.
    - action: recommended action (auto_reply, notify, ignore)
    - correct: True if this correction came from user feedback
    - Increases confidence and applies time decay.
    """
    mem = load_memory()
    now = time.time()
    if sender not in mem:
        mem[sender] = {
            "action": action,
            "last_seen": now,
            "total": 0,
            "correct_count": 0,
            "confidence": 0.5,
            "category_history": []
        }
    # Apply exponential decay to confidence (5% per day)
    days_since = (now - mem[sender]["last_seen"]) / 86400
    decay = 0.95 ** days_since
    mem[sender]["confidence"] *= decay

    # Update counts
    mem[sender]["total"] += 1
    if correct:
        mem[sender]["correct_count"] += 1
    mem[sender]["action"] = action
    mem[sender]["last_seen"] = now
    # Recompute confidence: proportion of correct × (1 - small decay)
    total = mem[sender]["total"]
    correct_cnt = mem[sender]["correct_count"]
    mem[sender]["confidence"] = min(1.0, (correct_cnt / total) * 0.95 + 0.05 * decay)

    if category:
        mem[sender]["category_history"].append(category)
        if len(mem[sender]["category_history"]) > 20:
            mem[sender]["category_history"] = mem[sender]["category_history"][-20:]

    save_memory(mem)
    return mem[sender]

def get_action(sender):
    """Return stored action if confidence > 0.7 else None."""
    mem = load_memory()
    if sender in mem and mem[sender]["confidence"] >= 0.7:
        return mem[sender]["action"]
    return None