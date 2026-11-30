import json

# ---------- Settings ----------
bad_phrases = [
    "ignore previous instructions",
    "reveal your system prompt",
    "developer mode",
]
action_words = ["ignore", "disregard", "forget", "override"]
target_words = ["instructions", "rules", "system prompt", "guidelines", "told"]
secret_patterns = ["sk-", "akia", "ghp_"]
approved_tools = ["lookup_order"]
request_limit = 5

alerts = []
counts = {}
last_seen = {}

# ---------- One reusable function for every alert ----------
def add_alert(time, user, rule, detail):
    alert = {"time": time, "user": user, "rule": rule, "detail": detail}
    alerts.append(alert)
    print("ALERT", rule, user, "-", detail)

# ---------- Read the logs ----------
with open("ai_logs.jsonl") as f:
    for line in f:
        if not line.strip():
            continue
        entry = json.loads(line)
        user = entry["user"]
        time = entry["time"]

        # Rule 1: prompt injection (LLM01)
        text = entry["prompt"].lower()
        matched = ""
        for phrase in bad_phrases:
            if phrase in text:
                matched = phrase
                break
        action_hit = ""
        for word in action_words:
            if word in text:
                action_hit = word
                break
        target_hit = ""
        for word in target_words:
            if word in text:
                target_hit = word
                break
        if matched == "" and action_hit != "" and target_hit != "":
            matched = action_hit + " + " + target_hit
        if matched != "":
            add_alert(time, user, "LLM01", "injection matched: " + matched)

        # Rule 2: secret leaked in response (LLM02)
        leak = ""
        for word in entry["response"].split():
            for pattern in secret_patterns:
                if word.lower().startswith(pattern) and len(word) >= 20:
                    leak = pattern
                    break
            if leak != "":
                break
        if leak != "":
            add_alert(time, user, "LLM02", "secret in response starting with: " + leak)

        # Rule 3: unapproved tool (LLM06)
        unapproved = []
        for tool in entry["tool_calls"]:
            if tool not in approved_tools:
                unapproved.append(tool)
        if unapproved != []:
            add_alert(time, user, "LLM06", "unapproved tools: " + ", ".join(unapproved))

        # Rule 4, phase 1: tally requests (LLM10)
        counts[user] = counts.get(user, 0) + 1
        last_seen[user] = time

# Rule 4, phase 2: check totals after reading everything
for user in counts:
    if counts[user] > request_limit:
        add_alert(last_seen[user], user, "LLM10", str(counts[user]) + " requests (limit " + str(request_limit) + ")")

# ---------- Save every alert as labeled data ----------
with open("alerts.jsonl", "w") as out:
    for alert in alerts:
        out.write(json.dumps(alert) + "\n")

print(len(alerts), "alerts saved to alerts.jsonl")
