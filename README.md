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
| 1 | Python + LLM fundamentals, first local model | ✅ Complete — Experiment 001 measured and published (Nov 19–29) |
| 2–3 | StackTrace AI build | ⬜ Planned |
| 4 | vLLM on Kubernetes | ⬜ Planned |
| 5 | AWS ML Engineer cert | ⬜ Planned |
| 6 | Portfolio + write-ups | ⬜ Planned |

## Experiments

- [001 — What AI can run in 4 GB of RAM?](experiments/001-llm-on-4gb-ram/) — local LLM benchmarks on small hardware (3B results measured 2026-11-19, screenshot in the folder; walkthrough video live on YouTube; closed Nov 30 — 7B not run)

## Experiment roadmap — the GPU stack series (002–006)

Experiment 001 proved what AI runs on a laptop CPU. The next series goes one level down the stack: the tooling that decides whether a GPU cluster is actually ready to train or serve a model. These are the six pieces of the GPU platform world I have not worked with hands-on yet — Slurm, GPU drivers, DCGM, NCCL, InfiniBand/RoCE, and vLLM smoke tests — so each one gets the same treatment as 001: run it, measure it, publish the numbers. Where a step needs a real GPU, I'll rent one by the hour (my laptop has none); the whole series should cost under $10.

| # | Experiment | The question it answers | How |
|---|---|---|---|
| 002 | Serve a model with vLLM | How much faster is a real serving engine than Ollama on the same model? | Rent a small cloud GPU for an hour, serve qwen2.5:3b with vLLM, benchmark tokens/sec against Experiment 001's 12.1 tok/s Ollama baseline |
| 003 | Run a job on Slurm | How does the scheduler behind most big training clusters actually work? | Stand up a small Slurm cluster locally (Docker), submit the Experiment 001 benchmark as a batch job with `sbatch`, read the accounting output |
| 004 | GPU health: drivers + DCGM | How do you prove a GPU node is healthy before trusting it with a workload? | On the rented GPU box: `nvidia-smi` driver/CUDA checks, then `dcgmi discovery` and a DCGM health diagnostic, saved as a readiness report |
| 005 | NCCL bandwidth test | How fast do GPUs actually talk to each other, and what does a bad link look like? | Rent a 2-GPU box for an hour, run the NCCL all-reduce bandwidth test, publish the results table |
| 006 | InfiniBand vs RoCE, explained honestly | Why do training clusters need a special network, in plain words? | The one study-only entry: an explainer write-up and video from what 004–005 measured, clearly labelled as study, not hands-on |

Each finished experiment also feeds my gpu-cluster-readiness project: the checks I learn here become the readiness checks that tool automates.

## About me

I'm Bishow Pandey — Senior Software Engineer / Platform Engineer at Deloitte (remote, Kentucky, USA), 8+ years across AWS EKS/Kubernetes platforms, Java/Spring Boot microservices, and DevSecOps/application security.

- Blog: https://bishowpratap7.github.io/bishow-pandey-tech-blogs/
- LinkedIn: https://www.linkedin.com/in/bishowpandey
- X: https://x.com/bishowppandey
- YouTube: https://www.youtube.com/@bishowpandey

*Learning in public, from November 2025.*
