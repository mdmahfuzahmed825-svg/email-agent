# 📧 Email Auto-Reply Decision Agent

An intelligent, self‑learning email agent that reads your real inbox (IMAP), classifies each email using advanced heuristics, decides what to do (notify, auto‑reply, ignore), and gets smarter over time from your feedback – all without external machine learning libraries, running locally on your machine.

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green)

## ✨ Features

- **Smart Classification** – Detects urgency, meetings, questions, promotions, spam using headers + body patterns + sender reputation.
- **Adaptive Memory** – Learns from your corrections with time‑decay confidence (forgets old rules gradually).
- **Time‑Aware Decisions** – Silent hours (configurable) suppress notifications at night.
- **Auto‑Reply with Templates** – Editable JSON templates; rate‑limited (once per sender per hour).
- **Reply Loop Prevention** – Detects `Re:` threads and skips auto‑reply within 24h.
- **Web Dashboard** – (Optional) Flask‑based UI to review decisions, correct actions, and visualise memory.
- **Zero External ML** – No TensorFlow, PyTorch, or scikit‑learn – pure Python standard library (plus optional Flask for dashboard).

## 🚀 How It Works

1. **Fetch Emails** – Connects to your IMAP inbox, fetches unread messages from the last 24 hours.
2. **Classify** – Uses rules for urgency, meetings, promotional headers, question detection, sender analysis.
3. **Decide** – Combines classification with memory (if confidence > 0.7) and time rules (silent hours, thread detection).
4. **Act** – Sends auto‑reply, shows desktop notification, or ignores.
5. **Learn** – You can correct decisions via dashboard or CLI; corrections update memory with increased confidence.

## 📦 Installation

### Prerequisites
- Python 3.8+
- An email account with IMAP enabled (Gmail, Outlook, Yahoo, etc.)
- For Gmail: enable 2‑Factor Authentication and generate an **App Password**.

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/email-agent.git
   cd email-agent