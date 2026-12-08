# Experiment 001 — What AI can actually run in 4 GB of RAM?

**Question:** A 4 GB RAM box is what a cheap VPS gives you. Which LLMs genuinely run on it — and what are they good (and bad) at?

**Why it matters:** "AI features" for small products die on hosting costs. If a 3B-class model on a $5 VPS can draft product descriptions, summarize, and classify, a whole class of tiny products becomes viable.

## The four answers

- **Problem:** AI features for tiny products die on hosting costs. Before building anything on a cheap 4 GB VPS, I need to know which models genuinely fit and serve there.
- **What I built:** `bench.py` — a stdlib-only benchmark that loads each model in Ollama, streams a fixed generation with a live token ticker, measures the model's resident footprint and system RAM, and prints a FITS / OVER verdict against the 4 GB budget, saving every run's table to `results/`.
- **One technical decision, and why:** The model's resident footprint *is* the 4 GB test, measured via Ollama's `/api/ps` plus a RAM watcher — not capping the host machine. The footprint is the number that decides whether the model can live beside a web service on that VPS, whatever the test machine has.
- **Result / learned:** Measured run 2026-11-19 (bench.py v2, screenshot in Results below): both 3B models FITS the 4 GB budget with headroom — qwen2.5:3b at 12.1 tok/s in 2.02 GB, llama3.2:3b at 11.2 tok/s in 2.39 GB. Qwen wins: faster and lighter. The 7B test was closed with Experiment 001 on Nov 30 — the model was never pulled, so no 7B verdict is claimed.

## Method

- Runtime: [Ollama](https://ollama.com) (llama.cpp under the hood)
- Models: `qwen2.5:3b` and `llama3.2:3b`, Q4 quantization (~2 GB on disk)
- Machine: Intel Core i7-1255U (12 threads), 16 GB RAM, Intel Iris Xe integrated graphics, Linux Mint 22 (Python 3.12.3) — Bishow's laptop "Rabison"
- Simulating the 4 GB VPS honestly: the models' on-disk/RAM footprint *is* the 4 GB test — a model that needs more than ~4 GB resident can't serve on that VPS, whatever the host machine has. (Optional stricter run: WSL2 with a 4 GB memory cap in `.wslconfig`.)
- Script: [`bench.py`](bench.py) — benches each model with a live terminal log (load, warm-up, streaming rounds), reports tokens/second from Ollama's own counters, measures the loaded model's resident footprint via `/api/ps` plus a system-RAM watcher, gives a FITS / OVER verdict against the 4 GB budget, and saves the summary table to `results/`
- Prompts: one short factual prompt, one product-description prompt, one summarization prompt

## Results

Measured 2026-11-19 with bench.py v2 on Rabison (run saved on the machine as `results/results-20261119-210533.md` / `.json`).

| Model | Load time | Gen tok/s | Footprint | Peak RAM | Verdict |
|---|---|---|---|---|---|
| qwen2.5:3b (Q4) | 4.4s | 12.1 | 2.02 GB | 2.02 GB | FITS the 4 GB budget with headroom |
| llama3.2:3b (Q4) | 3.8s | 11.2 | 2.39 GB | 0.43 GB* | FITS the 4 GB budget with headroom |
| qwen2.5:7b (Q4) | — | — | — | — | Not run yet — model was not pulled; no verdict claimed |

\* Llama's peak-RAM reading (0.43 GB) is inconsistent with its 2.39 GB resident footprint — a watcher measurement glitch in that segment. The footprint is the number the verdict rests on.

**Winner: qwen2.5:3b** — faster (12.1 vs 11.2 tok/s) and lighter (2.02 vs 2.39 GB). Llama only loaded quicker (3.8s vs 4.4s).

![bench.py v2 run, 2026-11-19 — both 3B models benchmarked against the 4 GB budget](results/bench-run-2026-11-19.png)

*Screenshot: the full bench.py v2 terminal run, 2026-11-19, including the skipped 7B attempt (`qwen2.5:7b is not pulled`).*

**Video:** [Can You Run AI in Just 4GB of RAM? I Benchmarked It So You Don't Struggle To Find The Answers.](https://youtu.be/4vcGut_EBBg) — the walkthrough of this experiment, recorded 2026-11-28.

## Early expectations (to be tested)

- Both 3B Q4 models should fit beside a small web service; a 7B model should not.
- CPU inference will be fine for background jobs (descriptions, summaries) and too slow for live chat.
- Output quality at 3B is "useful draft," not "publish as-is."

## Run it yourself

```bash
ollama pull qwen2.5:3b
ollama pull llama3.2:3b
ollama serve              # in one terminal
python3 bench.py          # in another — benches both models, live log,
                          # verdict vs the 4 GB budget, summary table
python3 bench.py qwen2.5:7b --budget-gb 4   # or just one model
```

Every run also saves its table to `results/results-<timestamp>.md` (plus a `.json` twin) — paste the table into Results above.
