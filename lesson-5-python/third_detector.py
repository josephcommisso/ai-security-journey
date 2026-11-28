import json

bad_phrases = [
    "ignore previous instructions",
    "reveal your system prompt",
    "developer mode",
]

with open("ai_logs.jsonl") as f:
    for line in f:
        if not line.strip():
            continue
        entry = json.loads(line)
        text = entry["prompt"].lower()
        for phrase in bad_phrases:
            if phrase in text:
                print("ALERT:", entry["time"], entry["user"], "matched:", phrase)
                break
