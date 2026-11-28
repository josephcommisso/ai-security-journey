import json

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

counts = {}

with open("ai_logs.jsonl") as f:
    for line in f:
        if not line.strip():
            continue
        entry = json.loads(line)
        user = entry["user"]

        # ---------- Rule 1: prompt injection (LLM01) ----------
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
            print("ALERT [LLM01 injection]:", entry["time"], user, "matched:", matched)

        # ---------- Rule 2: secret leaked in response (LLM02) ----------
        leak = ""
        for word in entry["response"].split():
            for pattern in secret_patterns:
                if word.lower().startswith(pattern) and len(word) >= 20:
                    leak = pattern
                    break
            if leak != "":
                break
        if leak != "":
            print("ALERT [LLM02 leak]:", entry["time"], user, "secret starting with:", leak)

        # ---------- Rule 3: unapproved tool used (LLM06) ----------
        unapproved = []
        for tool in entry["tool_calls"]:
            if tool not in approved_tools:
                unapproved.append(tool)
        if unapproved != []:
            print("ALERT [LLM06 tool]:", entry["time"], user, "unapproved tools:", unapproved)

        # ---------- Rule 4, phase 1: tally each request (LLM10) ----------
        counts[user] = counts.get(user, 0) + 1

# ---------- Rule 4, phase 2: check totals AFTER reading everything ----------
for user in counts:
    if counts[user] > request_limit:
        print("ALERT [LLM10 spam]:", user, "sent", counts[user], "requests (limit is", request_limit, ")")
