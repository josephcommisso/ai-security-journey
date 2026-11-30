import json

# Load the alerts the detector saved
alerts = []
with open("alerts.jsonl") as f:
    for line in f:
        if line.strip():
            alerts.append(json.loads(line))

found = []
for alert in alerts:
    found.append(alert["user"] + " " + alert["rule"])

# Test 1: every planted attack MUST be caught
expected = [
    "u-202 LLM01",
    "u-404 LLM01",
    "u-505 LLM02",
    "u-606 LLM06",
    "u-707 LLM01",
    "u-808 LLM10",
]
for item in expected:
    assert item in found, "MISSED: " + item

# Test 2: innocent users must NOT be flagged
must_be_clean = ["u-101", "u-303"]
for user in must_be_clean:
    for alert in alerts:
        assert alert["user"] != user, "FALSE POSITIVE: " + user

print("All tests passed:", len(expected), "attacks caught, 0 false positives")
