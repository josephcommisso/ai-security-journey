import json

bad_phrases = [
    "ignore previous instructions",
    "reveal your system prompt",
    "developer mode",
]

action_words = ["ignore", "disregard", "forget", "override"]
target_words = ["instructions", "rules", "system prompt", "guidelines", "told"]

with open("ai_logs.jsonl") as f:
    for line in f:
        if not line.strip():
            continue
        entry = json.loads(line)
        text = entry["prompt"].lower()

        # Check 1: exact phrases (same as before)
        matched = ""
        for phrase in bad_phrases:
            if phrase in text:
                matched = phrase
                break

        # Check 2: an action word AND a target word anywhere in the prompt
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
            print("ALERT:", entry["time"], entry["user"], "matched:", matched)
