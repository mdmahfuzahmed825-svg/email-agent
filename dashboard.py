from flask import Flask, render_template_string, request, redirect, url_for, flash
import os
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = "your-secret-key-here-change-this-to-something-random"

MEMORY_FILE = "data/logs.json"
DECISION_LOG = "decision_log.txt"

def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)

def get_recent_decisions(limit=50):
    if not os.path.exists(DECISION_LOG):
        return []
    with open(DECISION_LOG, "r", encoding="utf-8") as f:
        lines = f.readlines()
    recent = []
    for line in reversed(lines):
        if len(recent) >= limit:
            break
        parts = line.strip().split(" | ")
        if len(parts) >= 4:
            recent.append({
                "timestamp": parts[0],
                "sender": parts[1],
                "decision": parts[2],
                "subject": " | ".join(parts[3:])
            })
    return recent

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>📧 Email Agent Dashboard</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        .header h1 {
            color: white;
            font-size: 2.5rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .header p {
            color: rgba(255,255,255,0.9);
            font-size: 1.1rem;
        }
        .card {
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
            padding: 20px;
            margin-bottom: 30px;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .card:hover {
            transform: translateY(-2px);
            box-shadow: 0 15px 35px rgba(0,0,0,0.15);
        }
        .card h2 {
            color: #333;
            border-left: 5px solid #667eea;
            padding-left: 15px;
            margin-bottom: 20px;
            font-size: 1.6rem;
        }
        .stats {
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .stat-box {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border-radius: 10px;
            padding: 15px 25px;
            flex: 1;
            text-align: center;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        }
        .stat-number {
            font-size: 2rem;
            font-weight: bold;
            color: #4a5568;
        }
        .stat-label {
            color: #718096;
            margin-top: 5px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            overflow-x: auto;
            display: block;
        }
        th, td {
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }
        th {
            background-color: #f7fafc;
            font-weight: 600;
            color: #2d3748;
        }
        tr:hover {
            background-color: #f7fafc;
        }
        .badge {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 500;
        }
        .badge-auto_reply { background: #e6f7ff; color: #1890ff; }
        .badge-notify { background: #fff7e6; color: #fa8c16; }
        .badge-ignore { background: #f6ffed; color: #52c41a; }
        select, button {
            padding: 6px 12px;
            border-radius: 6px;
            border: 1px solid #ccc;
            background: white;
            cursor: pointer;
            transition: all 0.2s;
        }
        button {
            background-color: #667eea;
            color: white;
            border: none;
            margin-left: 5px;
        }
        button:hover {
            background-color: #5a67d8;
            transform: scale(1.02);
        }
        select:hover {
            border-color: #667eea;
        }
        .flash-message {
            background: #c6f6d5;
            color: #22543d;
            padding: 12px 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            font-weight: 500;
            animation: fadeOut 3s ease forwards;
        }
        @keyframes fadeOut {
            0% { opacity: 1; }
            70% { opacity: 1; }
            100% { opacity: 0; display: none; }
        }
        .footer {
            text-align: center;
            color: white;
            margin-top: 20px;
            font-size: 0.9rem;
        }
        @media (max-width: 768px) {
            th, td { padding: 8px 10px; font-size: 0.85rem; }
            .stat-box { padding: 10px 15px; }
            .stat-number { font-size: 1.5rem; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📧 Email Agent Dashboard</h1>
            <p>Monitor decisions, correct mistakes, and train your AI assistant</p>
        </div>

        {% with messages = get_flashed_messages() %}
            {% if messages %}
                <div class="flash-message">
                    {% for msg in messages %}{{ msg }}<br>{% endfor %}
                </div>
            {% endif %}
        {% endwith %}

        <div class="card">
            <h2>📊 Statistics</h2>
            <div class="stats">
                <div class="stat-box">
                    <div class="stat-number">{{ decisions|length }}</div>
                    <div class="stat-label">Recent Decisions</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number">{{ memory|length }}</div>
                    <div class="stat-label">Learned Rules</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number">{{ decisions|selectattr("decision", "equalto", "auto_reply")|list|length }}</div>
                    <div class="stat-label">Auto‑replies</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number">{{ decisions|selectattr("decision", "equalto", "notify")|list|length }}</div>
                    <div class="stat-label">Notifications</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>📋 Recent Decisions (last 50)</h2>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr><th>Time</th><th>Sender</th><th>Decision</th><th>Subject</th><th>Correct?</th></tr>
                    </thead>
                    <tbody>
                        {% for item in decisions %}
                        <tr>
                            <td>{{ item.timestamp[:19] }}</td>
                            <td style="max-width: 250px; word-break: break-all;">{{ item.sender }}</td>
                            <td><span class="badge badge-{{ item.decision }}">{{ item.decision }}</span></td>
                            <td style="max-width: 400px; word-break: break-word;">{{ item.subject }}</td>
                            <td>
                                <form action="{{ url_for('correct') }}" method="post" style="display: flex; gap: 5px; flex-wrap: nowrap;">
                                    <input type="hidden" name="sender" value="{{ item.sender }}">
                                    <select name="new_action">
                                        <option value="auto_reply" {% if item.decision == 'auto_reply' %}selected{% endif %}>auto_reply</option>
                                        <option value="notify" {% if item.decision == 'notify' %}selected{% endif %}>notify</option>
                                        <option value="ignore" {% if item.decision == 'ignore' %}selected{% endif %}>ignore</option>
                                    </select>
                                    <button type="submit">✔️</button>
                                </form>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="card">
            <h2>🧠 Current Memory (learned rules)</h2>
            <div style="overflow-x: auto;">
                <table>
                    <thead><tr><th>Sender</th><th>Action</th></tr></thead>
                    <tbody>
                        {% for sender, action in memory.items() %}
                        <tr><td>{{ sender }}</td><td><span class="badge badge-{{ action }}">{{ action }}</span></td></tr>
                        {% else %}
                        <tr><td colspan="2">No memory rules yet. Use the "Correct" button to teach the agent.</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        <div class="footer">
            🔄 Auto-refresh every 10 seconds | Agent learns from your corrections
        </div>
    </div>
    <script>
        // Auto-refresh every 10 seconds (optional)
        setTimeout(function() {
            location.reload();
        }, 10000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    decisions = get_recent_decisions(50)
    memory = load_memory()
    return render_template_string(HTML_TEMPLATE, decisions=decisions, memory=memory)

@app.route('/correct', methods=['POST'])
def correct():
    sender = request.form.get('sender')
    new_action = request.form.get('new_action')
    if sender and new_action:
        memory = load_memory()
        memory[sender] = new_action
        save_memory(memory)
        with open(DECISION_LOG, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now()} | CORRECTION: {sender} set to {new_action}\n")
        flash(f"Updated {sender} → {new_action}")
    return redirect(url_for('index'))

if __name__ == '__main__':
    print("🌐 Beautiful Dashboard running at http://127.0.0.1:5000")
    print("Press Ctrl+C to stop.")
    app.run(debug=True, use_reloader=False)