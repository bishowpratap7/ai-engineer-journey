# Experiment 001 — What AI can actually run in 4 GB of RAM?

**Question:** A 4 GB RAM box is what a cheap VPS gives you. Which LLMs genuinely run on it — and what are they good (and bad) at?

**Why it matters:** "AI features" for small products die on hosting costs. If a 3B-class model on a $5 VPS can draft product descriptions, summarize, and classify, a whole class of tiny products becomes viable.

## Method

- Runtime: [Ollama](https://ollama.com) (llama.cpp under the hood)
- Models: `qwen2.5:3b` and `llama3.2:3b`, Q4 quantization (~2 GB on disk)
- Machine: Intel Core i7-1255U (12 threads), 16 GB RAM, Intel Iris Xe integrated graphics, Windows 11 64-bit — Bishow's laptop "Rabison"
- Simulating the 4 GB VPS honestly: the models' on-disk/RAM footprint *is* the 4 GB test — a model that needs more than ~4 GB resident can't serve on that VPS, whatever the host machine has. (Optional stricter run: WSL2 with a 4 GB memory cap in `.wslconfig`.)
- Script: [`bench.py`](bench.py) — benches each model with a live terminal log (load, warm-up, streaming rounds), reports tokens/second from Ollama's own counters, measures the loaded model's resident footprint via `/api/ps` plus a system-RAM watcher, gives a FITS / OVER verdict against the 4 GB budget, and saves the summary table to `results/`
- Prompts: one short factual prompt, one product-description prompt, one summarization prompt

## Results

| Model | Load time | Tokens/sec | Peak RAM | Notes |
|---|---|---|---|---|
| qwen2.5:3b (Q4) | TBD | TBD | TBD | |
| llama3.2:3b (Q4) | TBD | TBD | TBD | |

*(Filled in after the first run — real numbers only.)*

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
