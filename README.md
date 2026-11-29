# AI Engineer Journey — Bishow Pandey

**Senior Platform Engineer** (Java · Spring Boot · Kubernetes/EKS · Application Security) learning **AI/ML in public** — moving from platform engineering toward AI engineering, one working experiment at a time.

This repo is the trail: every entry is something I actually ran, built, or broke. No copied tutorials, no theory without an artifact.

## Why learn in public?

- It keeps me honest — a public log doesn't let a week quietly slip.
- It proves the work — anyone can claim "learning AI"; this repo shows the commits.
- It compounds — each experiment becomes a blog post, a demo, or a brick in a real product.

## This repo, in four answers

- **What problem it solves:** "Learning AI" is an uncheckable claim, and platform engineers moving into AI roles have no assessable proof. This repo is the proof trail — every entry is something I ran, built, or broke, with the numbers attached.
- **What I personally built:** The experiment system itself: the write-ups, the session-note workflow, and the tooling — including `bench.py` (v2: live terminal log, RAM footprint vs a budget, per-model verdict, results saved for the write-ups) in Experiment 001.
- **One technical decision, and why:** Artifacts over essays. No entry counts unless it ships something runnable with measured results, because an assessor can re-run a script but can't verify a summary of someone else's tutorial.
- **A result / what I learned:** Experiment 001 measured run, 2026-11-19 — both 3B models fit a 4 GB RAM budget with headroom on an ordinary laptop CPU: qwen2.5:3b at 12.1 tok/s in 2.02 GB, llama3.2:3b at 11.2 tok/s in 2.39 GB (full table and the terminal screenshot in the experiment folder). The honest lesson from the first run on 2026-11-15 stands: "it felt fast" is not evidence, so the bench script got a v2 that measures and saves the numbers before I write a single conclusion.

## The roadmap

| Phase | Focus | Artifact |
|---|---|---|
| Week 1 | Python for ML + LLM fundamentals; run a first model locally | Experiment 001: an LLM on 4 GB of RAM |
| Weeks 2–3 | Build #1 — **StackTrace AI**: Spring AI app that explains Java stack traces, with a 50-case evaluation set | Working app + published eval results |
| Week 4 | Build #2 — serve an open model with **vLLM on Kubernetes**, autoscaling + cost-per-token numbers | Helm chart + benchmark write-up |
| Week 5 | AWS Certified Machine Learning Engineer – Associate; LLM evaluation deep-dive | Certification + eval notes |
| Week 6 | Portfolio polish: write-ups, demos, positioning | Blog series + this repo, complete |

## Progress log

| Week | Focus | Status |
|---|---|---|
| 1 | Python + LLM fundamentals, first local model | 🟡 In progress |
| 2–3 | StackTrace AI build | ⬜ Planned |
| 4 | vLLM on Kubernetes | ⬜ Planned |
| 5 | AWS ML Engineer cert | ⬜ Planned |
| 6 | Portfolio + write-ups | ⬜ Planned |

## Experiments

- [001 — What AI can run in 4 GB of RAM?](experiments/001-llm-on-4gb-ram/) — local LLM benchmarks on small hardware (3B results measured 2026-11-19, screenshot in the folder; walkthrough video live on YouTube; 7B test still to come)

## About me

I'm Bishow Pandey — Senior Software Engineer / Platform Engineer at Deloitte (remote, Kentucky, USA), 8+ years across AWS EKS/Kubernetes platforms, Java/Spring Boot microservices, and DevSecOps/application security.

- Blog: https://bishowpratap7.github.io/bishow-pandey-tech-blogs/
- LinkedIn: https://www.linkedin.com/in/bishowpandey
- X: https://x.com/bishowppandey
- YouTube: https://www.youtube.com/@bishowpandey

*Learning in public, from November 2025.*
