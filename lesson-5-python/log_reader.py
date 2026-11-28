import json

with open("ai_logs.jsonl") as f:
    for line in f:
        entry = json.loads(line)
        print(entry["user"], "said:", entry["prompt"])
