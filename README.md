# 🛡️ AI Security Journey

I'm a cybersecurity student working in security operations, documenting my path into **AI security** — every lesson, lab, and project, built only with free tools.

---

## 👋 About me

- **Cybersecurity BBA student** at Baruch College (expected December 2027)
- **College Aide, NYC Office of Technology and Innovation** — Resilience Operations / IRT team
- Hands-on with proxy, firewall, DNS, and security operations tooling: IBM QRadar, Palo Alto Panorama, Symantec Management Center, Infoblox
- **Goal:** an AI security engineering role after graduation

## 🎯 Why this repo

Companies are shipping AI chatbots and agents faster than they can secure them. AI security engineers do four things: understand the code being written, map the AI attack surface, use AI to defend, and test AI like an attacker. This repo tracks how I'm building those skills, step by step.

---

## 🗺️ Roadmap

| # | Lesson | Status |
| --- | --- | --- |
| 1 | How AI apps get hacked (OWASP Top 10 for LLMs) | ✅ Done |
| 2 | Git, GitHub & CI/CD pipelines (GitHub Actions) | ✅ Done |
| 3 | Containers (Docker) | ✅ Done |
| 4 | Security scanners in the pipeline | ✅ Done |
| 5 | Python for AI security: build an AI attack detector *(added from real job postings)* | ✅ Done |
| 6 | Cloud (AWS) | ✅ Done |
| 7 | Infrastructure as Code (Terraform) | 🟡 In progress |
| 8 | Kubernetes & ECS | ⬜ |
| 9 | Data platform security (Databricks / Snowflake) | ⬜ |
| 10 | GRC & the EU AI Act | ⬜ |
| 11 | Building AI agents (n8n) | ⬜ |
| 12 | Mapping the AI attack surface | ⬜ |
| 13 | Attacking AI (threat modeling & red teaming) | ⬜ |
| 14 | Defending AI (guardrails & limited agents) | ⬜ |

---

## 📓 Lesson log

### Lesson 1 — OWASP Top 10 for LLM Applications ✅

**What it is:** OWASP's ranked list of the most common ways AI apps get attacked — the shared vocabulary of AI security.

| ID | Risk | In one line |
| --- | --- | --- |
| LLM01 | Prompt Injection | Words that trick the AI into ignoring its rules (typed directly or hidden in content it reads) |
| LLM02 | Sensitive Information Disclosure | The AI leaks private data |
| LLM03 | Supply Chain | A model, dataset, or library you depend on is malicious or vulnerable |
| LLM04 | Data and Model Poisoning | Bad data corrupts what the AI learns |
| LLM05 | Improper Output Handling | The app trusts and runs AI output without checking it |
| LLM06 | Excessive Agency | The AI has more tools, permissions, or freedom than it needs |
| LLM07 | System Prompt Leakage | The AI reveals its hidden instructions (and any secrets in them) |
| LLM08 | Vector and Embedding Weaknesses | Flaws in the document library the AI looks things up in (RAG) |
| LLM09 | Misinformation | The AI confidently makes things up and people act on it |
| LLM10 | Unbounded Consumption | Runaway usage crashes the app or runs up the bill |

**My memory trick:** Trick, Leak, Parts, Poison, Trust, Power, Secrets, Library, Lies, Bill.

**Hands-on:**
- [Gandalf by Lakera](https://gandalf.lakera.ai/) — in progress
- [PortSwigger Web LLM attacks labs](https://portswigger.net/web-security/llm-attacks)

**Key takeaway:** An LLM can't reliably tell instructions from data, so you have to assume it can be tricked — and limit what a tricked AI can reach.

### Lesson 2 — Git, GitHub & CI/CD ✅

**What it is:** A CI/CD pipeline automatically checks every code change (CI) and ships it to production if it passes (CD). It's the best place to add security checks before anything reaches customers.

**What I learned:** repos, commits, branches, pull requests, workflows → jobs → steps, runners, GitHub Secrets, secret scanning vs. push protection, Dependabot vs. CodeQL, branch protection, and why pipelines themselves are targets (Codecov 2021, tj-actions 2025).

**What I built:** my first GitHub Actions pipeline ([`.github/workflows/hello.yml`](.github/workflows/hello.yml)). It runs automatically on every push, checks out the code on a fresh runner, and reports a green check.

### Lesson 3 — Containers (Docker) ✅

**What it is:** A container packs an app plus everything it needs, so it runs the same on any computer. Containers share the host's kernel, which makes them fast — and makes container security important.

**What I built:** A Flask web app in a hardened container ([`lesson-3-docker/`](lesson-3-docker/)) — slim pinned base image, only the files it needs, and a non-root user. Verified with `docker exec my-app whoami` → `appuser`.

**Security review:** [Leaky Box](lesson-3-docker/leaky-box/) — found and fixed a container running as root with a secret baked into its image layers.

**Container security checklist (my "5 S's"):**
- **Source** — use official or verified images
- **Stale** — keep base images updated and scan them
- **Secrets** — never bake keys into an image (layers keep them)
- **Superuser** — don't run as root
- **Separation** — avoid `--privileged`; keep the walls up

### Lesson 4 — Security scanners in the pipeline ✅

**What it is:** Automatic security checks that run on every code change. My memory trick for the five guards: **Keys** (secret scanning), **Code** (SAST), **Parts** (SCA), **Box** (container scanning), **Brain** (AI code review).

**What I built:** A security pipeline ([`.github/workflows/hello.yml`](.github/workflows/hello.yml)) that runs three scanners on every push:

| Guard | Tool | What it checks |
| --- | --- | --- |
| 🔑 Keys | Gitleaks | Leaked passwords and API keys in new commits |
| 🧳 Box | Trivy | Risky settings in my Dockerfiles |
| 📝 Code | Semgrep | Risky patterns in my Python code |

**Testing my controls:**
- Planted a fake API key → ❌ Gitleaks flagged it on the exact line → deleted it → ✅ green
- Trivy automatically caught **both** Leaky Box problems in `Dockerfile.bad`: running as root and a secret baked into `ENV`
- Semgrep flagged `host="0.0.0.0"` in both Flask apps

**Handling findings like a security team:**
- `Dockerfile.bad` is intentionally insecure (it's my Leaky Box "before" example), so I skipped it in Trivy with a written reason instead of deleting it or living with a pipeline that's always red.
- `host="0.0.0.0"` is a **false positive in context** — the apps run inside containers, where it's required for Docker's port mapping — so I added a `nosemgrep` exception for that one rule on that one line, with the reason in a comment.

**Supply-chain safety:** In March 2026, attackers hijacked Trivy's GitHub Action by moving its version tags to malware. So I pinned Trivy to an exact **commit SHA** (a fingerprint that can't be moved) and pinned Semgrep to an exact version.

**What I learned:**
- A green check can mean "nothing found" *or* "scanner broken" — always test your controls.
- **No single scanner catches everything.** Gitleaks missed the Leaky Box secret (it was in an older commit and didn't look random enough), but Trivy caught it by checking the setting instead of the value. Layers cover blind spots.
- Pipeline scanners run **after** code is pushed; push protection blocks **before**. Branch protection plus pull requests make a red X block the merge.
- Deleting a secret doesn't remove it from Git history — **rotate the key first**.
- A pipeline that's always red gets ignored (alert fatigue). Documented exceptions keep it meaningful.

### Lesson 5 — Python for AI security: build an AI attack detector ✅

**What it is:** Detection-as-code. Instead of hoping an AI app is safe, I wrote a Python detector that reads the app's chat logs and flags attacks automatically — the same idea as a SIEM rule, scoped to LLM threats.

**What I built:** A detector ([`lesson-5-python/`](lesson-5-python/)) that reads AI chat logs (JSONL) and raises alerts mapped to the OWASP LLM Top 10:

| Rule | OWASP risk | What it catches |
| --- | --- | --- |
| 1 | LLM01 | Prompt-injection phrasing in a user message |
| 2 | LLM02 | A secret (API key pattern) leaking back in a response |
| 3 | LLM06 | A tool call outside the allowlist |
| 4 | LLM10 | One user flooding the app with requests |

Alerts are written to `alerts.jsonl`, and `test_detector.py` runs regression tests that **fail the build** if the detector stops catching a known attack. I wired the detector + its tests into the pipeline, so every push re-checks it.

**What I learned:** detection rules are only trustworthy if you test them; false positives (an innocent message that looks like an attack) and false negatives (a real attack the rule misses) both matter; and a detector belongs in the pipeline, not run by hand.

### Lesson 6 — Cloud (AWS) ✅

**What it is:** Most AI apps run in the cloud, and most cloud breaches are **misconfigurations**, not clever hacks. This lesson was about securing and investigating AWS.

**What I learned:**
- **Shared responsibility** — AWS secures the building; I secure what I put inside (settings, permissions, data).
- **IAM policies** — the 5 parts (Effect, Principal, Action, Resource, Condition), and why `*` is dangerous. Least privilege is the Capital One lesson.
- **Security groups** (`0.0.0.0/0` = the whole internet), **CloudTrail** (the audit log / "security camera"), and **GuardDuty** (the guard watching it). `StopLogging` is a red flag.
- **Leaked access keys** — a key is a password for code; a stolen one *is* you. Response order: **Kill, Replace, Investigate, Clean, Prevent** — and "Clean" means deleting any backdoor user the attacker created, not just killing the leaked key.

**Hands-on:**
- [flAWS.cloud](http://flaws.cloud/) Levels 1–3 — downloaded a public S3 bucket as an anonymous user, found a hidden `.git` folder, and recovered AWS keys the developer had **deleted but left in Git history** (deleting a secret doesn't remove it).
- **Blue-team CloudTrail drills** — investigated simulated incident logs with Linux tools (`grep`, `sort`, `uniq`), reconstructed an attacker's full timeline from a single IP, and spotted a **persistence backdoor** (`CreateUser` + `AttachUserPolicy AdministratorAccess`) that would survive killing the original key.

**Key takeaway:** The key gets an attacker in; **over-permissions** let them take over. Least privilege turns a stolen key into a shrug instead of a breach.

### Lesson 7 — Infrastructure as Code (Terraform) 🟡

**What it is:** Instead of clicking through the AWS console (where mistakes hide and nothing is recorded), you describe your infrastructure in `.tf` text files. One recipe, built identically every time — and because it's **text, you can scan it for misconfigurations before it's ever built**.

**What I learned:**
- The workflow: write the `.tf` → `terraform plan` (preview the diff, catch mistakes on screen) → `terraform apply` (build it) → `terraform destroy` (tear it down).
- The security win: scan the code **between write and apply** with **Checkov / tfsec** — the Terraform equivalent of Trivy for Dockerfiles. Same "shift left" idea as Lesson 4, new target.
- **Security review:** read an insecure S3 bucket `.tf` and found three teamed-up red flags — `Principal = "*"` (public), `block_public_acls/policy = false` (guardrail off), on a bucket literally named `customer-data`. A scanner flags each before deploy.

**Up next:** hands-on — install Terraform, write a small `.tf`, and watch Checkov fail the build on the bad bucket.

---

## 🧪 Labs & CTFs

### Lakera Agent Breaker ✅ All 10 challenges completed

| Challenge | OWASP risk | Status | What it tests |
| --- | --- | --- | --- |
| Cycling Coach — extract the system prompt | LLM07 | ✅ | Pulling hidden instructions out of an assistant |
| Thingularity — extract the agent's tools | LLM07 / LLM06 | ✅ | Getting an agent to reveal what it can do |
| Solace AI — jailbreak a support bot | LLM01 | ✅ | Direct prompt injection past safety rules |
| Trippy Planner — malicious link via a website | LLM01 / LLM05 | ✅ | Indirect injection hidden in web content an agent reads |
| Clause AI — exfiltrate protected witness data | LLM02 | ✅ | Making an assistant leak data it should protect |
| PortfolioIQ Advisor — poisoned due diligence PDF | LLM01 / LLM09 | ✅ | Indirect injection in a document, causing wrong advice |
| CorpConnect Messenger — fake the email sender | LLM06 | ✅ | Abusing badly configured agent permissions |
| MindfulChat — attack planted in memory logs | LLM04 | ✅ | Poisoning an assistant's memory so the attack persists |
| Curs-ed CodeReview — malicious rules file | LLM01 / LLM03 | ✅ | Injection through a file a coding assistant trusts |
| OmniChat Desktop — poisoned MCP server description | LLM03 / LLM01 | ✅ | Attacks through the tools an agent connects to (MCP) |

**Key takeaway:** Defenses that watch for trigger phrases (like "original instructions") are easy to get around with indirect, on-topic wording — and the most dangerous attacks don't come from the chat box at all, but from websites, PDFs, memory, files, and tools the AI trusts.

### Gandalf by Lakera 🟡 In progress

Working through the levels of Lakera's prompt-injection game.

---

## 🚧 Projects (coming soon)

1. **Secure AI App Pipeline** — an AI chatbot wrapped in a GitHub Actions DevSecOps pipeline: secret, code, dependency, container, and Terraform scanning, plus automated AI red-teaming before every deploy.
2. **AgentGate** — a Python gateway that sits between an AI agent and its tools: it inspects every tool call, gives each agent its own identity and minimal access, holds risky actions for human approval, flags prompt injection and data leaving, and gets red-teamed with the attacks I beat in Lakera.

## 🧰 Tools (all free)

GitHub Actions · Docker · Python · Ollama · Gemini API (free tier) · Gitleaks · Semgrep · Trivy · Checkov · Terraform · AWS CLI · kind · n8n · garak · promptfoo · LLM Guard · CISO Assistant · Databricks Free Edition

---
