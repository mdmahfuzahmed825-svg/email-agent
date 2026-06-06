# 📧 Smart Email Agent – Personal Email Assistant

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An intelligent, self‑learning email agent that reads your real inbox (IMAP), classifies each email using advanced heuristics, decides what to do (notify, auto‑reply, ignore), and gets smarter over time from your feedback – all without external machine learning libraries, running locally on your machine.

## 🎯 Real‑World Problem Solved

Professionals and students receive dozens of emails daily – urgent messages get lost in spam, newsletters, and routine replies. Manually sorting, replying, and flagging important emails wastes hours every week.

**This Email Agent solves it by:**
- Automatically classifying each email (urgent, meeting, personal, promotional, spam)
- Deciding the right action: notify me, auto‑reply, or ignore
- Learning from your corrections – it gets smarter over time
- Running locally (no cloud, full privacy)

**Result:** Never miss an urgent email, save hours of manual work, and maintain professional communication – with zero ongoing effort.

## ✨ Features

- **Smart Classification** – Detects urgency, meetings, questions, promotions, spam using headers + body patterns + sender reputation.
- **Adaptive Memory** – Learns from your corrections with time‑decay confidence (forgets old rules gradually).
- **Time‑Aware Decisions** – Silent hours (configurable) suppress notifications at night.
- **Auto‑Reply with Templates** – Editable JSON templates; rate‑limited (once per sender per hour).
- **Reply Loop Prevention** – Detects `Re:` threads and skips auto‑reply within 24h.
- **Web Dashboard** – Optional Flask‑based UI to review decisions, correct actions, and visualise memory.
- **Zero External ML** – No TensorFlow, PyTorch, or scikit‑learn – pure Python standard library.

## 🧠 System Diagram

```mermaid
graph LR
    A[📥 New Email] --> B[🏷️ Classifier]
    B --> C{⚖️ Decision Engine}
    C -->|Urgent/Meeting| D[🔔 Notify]
    C -->|Personal/Normal| E[✉️ Auto‑Reply]
    C -->|Spam/Promo| F[🗑️ Ignore]
    D & E & F --> G[🧠 Memory & Logs]
    G -->|Feedback| B
```

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- An email account with IMAP enabled (Gmail, Outlook, Yahoo, etc.)
- **For Gmail:** [Enable 2‑Factor Authentication](https://support.google.com/accounts/answer/185833) and generate an **App Password**.

### Step 1 – Clone the repository
```bash
git clone https://github.com/mdmahfuzahmed825-svg/email-agent.git
cd email-agent
```

### Step 2 – Create a virtual environment (recommended)
**Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```
**Mac / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3 – Install dependencies
```bash
pip install python-dotenv plyer
```
*For the web dashboard, also install Flask:* `pip install flask`

### Step 4 – Create the `.env` file
Create a file named `.env` in the project root with the following content:
```ini
EMAIL=your_email@gmail.com
APP_PASSWORD=your_app_password_or_normal_password
IMAP_SERVER=imap.gmail.com
SMTP_SERVER=smtp.gmail.com
SILENT_HOURS_START=22
SILENT_HOURS_END=8
```
Replace the values with your actual email credentials.  
For other email providers, use the correct IMAP/SMTP servers (see table below).

| Provider | IMAP Server | SMTP Server |
|----------|-------------|-------------|
| Gmail | imap.gmail.com | smtp.gmail.com |
| Outlook / Hotmail | outlook.office365.com | smtp.office365.com |
| Yahoo | imap.mail.yahoo.com | smtp.mail.yahoo.com |

### Step 5 – Run the email agent
```bash
python main.py
```
The agent will poll every 30 seconds and process new unread emails from the last 24 hours.

### Step 6 – (Optional) Run the web dashboard
Open a **second terminal**, activate the virtual environment, and run:
```bash
python dashboard.py
```
Then open your browser at `http://127.0.0.1:5000` to review decisions, correct actions, and see the agent’s memory.

## 🖥️ Usage

### Basic usage
- The agent runs continuously. It checks for new unread emails every 30 seconds.
- Each email is classified and acted upon (notify, auto‑reply, ignore).
- All decisions are logged in `decision_log.txt`.

### Training the agent
- Use the **web dashboard** to review past decisions.
- Click **Correct** next to any decision and choose the correct action.
- The agent updates its memory (confidence‑based) and will use the correct action for that sender in the future.

### Resetting memory
To clear all learned rules and logs:
```bash
# Windows
del data\memory.json decision_log.txt
# Mac/Linux
rm data/memory.json decision_log.txt
```

## 📁 Project Structure

```
email-agent/
├── main.py              # Polling loop, IMAP fetch
├── agent.py             # Orchestrates classification, decision, actions
├── classifier.py        # Advanced rule‑based classification
├── decision_engine.py   # Time‑aware, thread detection, memory integration
├── actions.py           # Auto‑reply (template, rate‑limited), notifications
├── memory.py            # Time‑decay memory with confidence
├── dashboard.py         # (Optional) Flask web dashboard
├── templates.json       # Editable reply templates
├── .env                 # Your credentials (ignored by git)
├── data/                # Stores memory.json (learned rules)
└── decision_log.txt     # Log of all decisions
```

## ⚙️ Configuration

| Environment Variable | Description |
|----------------------|-------------|
| `EMAIL` | Your email address |
| `APP_PASSWORD` | App password (or normal password for non‑Gmail) |
| `IMAP_SERVER` | IMAP server address (e.g., imap.gmail.com) |
| `SMTP_SERVER` | SMTP server address (e.g., smtp.gmail.com) |
| `SILENT_HOURS_START` | Hour (0‑23) when silent period starts (default 22) |
| `SILENT_HOURS_END` | Hour (0‑23) when silent period ends (default 8) |

## 📝 Example Decision Flow

| Email Content | Classification | Decision (work hours) |
|---------------|----------------|------------------------|
| “ASAP: server down” | urgent | notify + auto‑reply |
| “Zoom meeting tomorrow?” | meeting | notify + auto‑reply |
| “Hi, can you review this?” | personal | auto‑reply |
| “Newsletter: 50% off” | promotional | ignore |
| “Your order shipped” | normal | auto‑reply |

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'dotenv'` | Run `pip install python-dotenv` |
| `Authentication failed` | Use an app password (Gmail) or check credentials |
| `ConnectionRefusedError` | Check IMAP server address and port (993) |
| `No emails found` | Ensure you have unread emails from the last 24 hours |

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License

MIT – free for personal and commercial use.

## 🙏 Acknowledgements

- Built with Python standard library
- Inspired by the need to keep email under control without sending data to the cloud
- Special thanks to my instructor for guidance

## 📬 Contact

- GitHub: [mdmahfuzahmed825-svg](https://github.com/mdmahfuzahmed825-svg)
- Project Link: [https://github.com/mdmahfuzahmed825-svg/email-agent](https://github.com/mdmahfuzahmed825-svg/email-agent)