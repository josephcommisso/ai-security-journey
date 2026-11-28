import json

bad_phrases = [
    "ignore previous instructions",
    "reveal your system prompt",
    "developer mode",
]
action_words = ["ignore", "disregard", "forget", "override"]
target_words = ["instructions", "rules", "system prompt", "guidelines", "told"]

secret_patterns = ["sk-", "akia", "ghp_"]

with open("ai_logs.jsonl") as f:
    for line in f:
        if not line.strip():
            continue
        entry = json.loads(line)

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
            print("ALERT [LLM01 injection]:", entry["time"], entry["user"], "matched:", matched)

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
            print("ALERT [LLM02 leak]:", entry["time"], entry["user"], "secret starting with:", leak)
