#!/usr/bin/env python3
"""Experiment 001 bench — what AI can actually run in 4 GB of RAM?

Benchmarks local Ollama models with a live terminal log:
  - timestamped phase log (check, load, warm-up, benchmark rounds)
  - a live token ticker while each generation streams
  - real memory numbers: Ollama's loaded-model size (/api/ps) plus a
    system-RAM watcher sampling /proc/meminfo during the run
  - a per-model verdict against the RAM budget (default 4 GB)
  - a summary table at the end, also saved to results/ as .md and .json
    so the numbers drop straight into the experiment README

Pure stdlib — no pip installs needed.

Usage:
    python3 bench.py                          # qwen2.5:3b + llama3.2:3b
    python3 bench.py qwen2.5:7b               # one model
    python3 bench.py qwen2.5:3b qwen2.5:7b --budget-gb 4 --rounds 2
"""
import argparse
import json
import os
import platform
import sys
import threading
import time
import urllib.request
from datetime import datetime

HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
GEN_URL = f"{HOST}/api/generate"
PS_URL = f"{HOST}/api/ps"
TAGS_URL = f"{HOST}/api/tags"

PROMPT = (
    "In about 80 words, describe a stainless steel water bottle "
    "for a product page. Be specific and upbeat."
)
WARMUP_PROMPT = "Say 'ready'."

TTY = sys.stdout.isatty()
C = (
    {"dim": "\033[2m", "bold": "\033[1m", "green": "\033[32m",
     "yellow": "\033[33m", "red": "\033[31m", "cyan": "\033[36m", "x": "\033[0m"}
    if TTY else {k: "" for k in ("dim", "bold", "green", "yellow", "red", "cyan", "x")}
)
T0 = time.time()


def log(msg: str = "", color: str = "") -> None:
    stamp = datetime.now().strftime("%H:%M:%S")
    elapsed = time.time() - T0
    prefix = f"{C['dim']}[{stamp} +{elapsed:6.1f}s]{C['x']}"
    print(f"{prefix} {color}{msg}{C['x'] if color else ''}", flush=True)


def gb(n_bytes: float) -> float:
    return n_bytes / (1024 ** 3)


def http_json(url: str, payload: dict | None = None, timeout: int = 900) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


class RamWatcher(threading.Thread):
    """Samples MemAvailable from /proc/meminfo; tracks the lowest point."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.baseline_kb = self._avail_kb()
        self.min_kb = self.baseline_kb
        self._stop = threading.Event()

    @staticmethod
    def _avail_kb() -> int | None:
        try:
            with open("/proc/meminfo") as fh:
                for line in fh:
                    if line.startswith("MemAvailable:"):
                        return int(line.split()[1])
        except OSError:
            return None
        return None

    def run(self) -> None:
        while not self._stop.is_set():
            v = self._avail_kb()
            if v is not None and (self.min_kb is None or v < self.min_kb):
                self.min_kb = v
            self._stop.wait(0.15)

    def stop(self) -> None:
        self._stop.set()

    def peak_used_gb(self) -> float | None:
        if self.baseline_kb is None or self.min_kb is None:
            return None
        return gb((self.baseline_kb - self.min_kb) * 1024)


def stream_generate(model: str, prompt: str, keep_alive: str = "10m") -> tuple[dict, str]:
    """Stream one generation; live ticker on TTY; returns (final stats, text)."""
    body = json.dumps({"model": model, "prompt": prompt,
                       "stream": True, "keep_alive": keep_alive}).encode()
    req = urllib.request.Request(GEN_URL, data=body,
                                 headers={"Content-Type": "application/json"})
    text_parts: list[str] = []
    tokens = 0
    started = time.time()
    final: dict = {}
    with urllib.request.urlopen(req, timeout=900) as resp:
        for raw in resp:
            if not raw.strip():
                continue
            chunk = json.loads(raw)
            piece = chunk.get("response", "")
            if piece:
                text_parts.append(piece)
                tokens += 1
                if TTY:
                    rate = tokens / max(time.time() - started, 0.01)
                    print(f"\r{C['dim']}    generating… {tokens} tokens "
                          f"at ~{rate:.1f} tok/s{C['x']}", end="", flush=True)
            if chunk.get("done"):
                final = chunk
    if TTY:
        print("\r" + " " * 60 + "\r", end="", flush=True)
    return final, "".join(text_parts)


def loaded_size_gb(model: str) -> float | None:
    """Resident size of the loaded model from /api/ps (the 4 GB test number)."""
    try:
        ps = http_json(PS_URL, timeout=15)
    except Exception:
        return None
    for m in ps.get("models", []):
        if m.get("name") == model or m.get("model") == model:
            return gb(m.get("size", 0))
    return None


def bench_model(model: str, budget_gb: float, rounds: int) -> dict:
    log(f"── {model} " + "─" * max(0, 46 - len(model)), C["bold"])
    result: dict = {"model": model, "status": "ok"}

    tags = http_json(TAGS_URL, timeout=15)
    names = {m.get("name") for m in tags.get("models", [])}
    if model not in names:
        log(f"SKIP: {model} is not pulled. Fix: ollama pull {model}", C["yellow"])
        return {"model": model, "status": "not_pulled"}

    watcher = RamWatcher()
    watcher.start()
    try:
        log("loading + warm-up…")
        t0 = time.time()
        http_json(GEN_URL, {"model": model, "prompt": WARMUP_PROMPT,
                            "stream": False, "keep_alive": "10m"}, timeout=900)
        load_s = time.time() - t0
        result["load_s"] = round(load_s, 1)
        log(f"loaded in {load_s:.1f}s", C["green"])

        size_gb = loaded_size_gb(model)
        result["footprint_gb"] = round(size_gb, 2) if size_gb else None
        if size_gb is not None:
            log(f"resident footprint: {size_gb:.2f} GB (budget {budget_gb:.0f} GB)")

        rates: list[float] = []
        sample = ""
        for r in range(1, rounds + 1):
            log(f"benchmark round {r}/{rounds}…")
            stats, text = stream_generate(model, PROMPT)
            eval_count = stats.get("eval_count", 0)
            eval_secs = stats.get("eval_duration", 0) / 1e9
            prompt_count = stats.get("prompt_eval_count", 0)
            prompt_secs = stats.get("prompt_eval_duration", 0) / 1e9
            rate = eval_count / eval_secs if eval_secs else 0.0
            rates.append(rate)
            sample = text
            log(f"round {r}: {eval_count} tokens in {eval_secs:.1f}s "
                f"= {rate:.1f} tok/s "
                f"(prompt {prompt_count} tokens at "
                f"{prompt_count / prompt_secs if prompt_secs else 0:.1f} tok/s)")
        result["gen_tps"] = round(sum(rates) / len(rates), 1) if rates else 0.0
        result["gen_tps_best"] = round(max(rates), 1) if rates else 0.0
        result["sample"] = sample.strip()[:300]

        peak = watcher.peak_used_gb()
        result["peak_ram_gb"] = round(peak, 2) if peak is not None else None
        if peak is not None:
            log(f"peak system RAM used during run: {peak:.2f} GB")

        if size_gb is None:
            verdict = "UNKNOWN (could not read /api/ps)"
        elif size_gb <= budget_gb * 0.85:
            verdict = f"FITS the {budget_gb:.0f} GB budget with headroom"
        elif size_gb <= budget_gb:
            verdict = f"FITS the {budget_gb:.0f} GB budget, tight"
        else:
            verdict = f"OVER the {budget_gb:.0f} GB budget"
        result["verdict"] = verdict
        color = C["green"] if verdict.startswith("FITS") else C["red"]
        log(f"verdict: {verdict}", color)
        log(f"sample output: {sample.strip()[:160]}…")
    finally:
        watcher.stop()
        try:  # unload so the next model's RAM reading starts clean
            http_json(GEN_URL, {"model": model, "prompt": "",
                                "stream": False, "keep_alive": 0}, timeout=30)
        except Exception:
            pass
    return result


def print_summary(results: list[dict], budget_gb: float) -> str:
    rows = [r for r in results if r["status"] == "ok"]
    skipped = [r for r in results if r["status"] != "ok"]
    lines = []
    lines.append("")
    lines.append(f"{C['bold']}SUMMARY — Experiment 001, budget {budget_gb:.0f} GB{C['x']}")
    header = f"{'Model':<16} {'Load':>7} {'Gen tok/s':>10} {'Footprint':>10} {'Peak RAM':>9}  Verdict"
    lines.append(header)
    lines.append("─" * len(header))
    for r in rows:
        fp = f"{r['footprint_gb']:.2f} GB" if r["footprint_gb"] is not None else "—"
        pk = f"{r['peak_ram_gb']:.2f} GB" if r["peak_ram_gb"] is not None else "—"
        lines.append(
            f"{r['model']:<16} {r['load_s']:>6.1f}s {r['gen_tps']:>10.1f} "
            f"{fp:>10} {pk:>9}  {r['verdict']}")
    for r in skipped:
        lines.append(f"{r['model']:<16} SKIPPED (not pulled — ollama pull {r['model']})")
    text = "\n".join(lines)
    print(text, flush=True)

    md = ["| Model | Load time | Tokens/sec | Peak RAM | Notes |",
          "|---|---|---|---|---|"]
    for r in rows:
        fp = (f"{r['footprint_gb']:.2f} GB footprint"
              if r["footprint_gb"] is not None else "—")
        md.append(f"| {r['model']} | {r['load_s']:.1f}s | {r['gen_tps']:.1f} "
                  f"(best {r['gen_tps_best']:.1f}) | {fp} | {r['verdict']} |")
    return "\n".join(md)


def main() -> None:
    ap = argparse.ArgumentParser(description="Ollama bench for Experiment 001")
    ap.add_argument("models", nargs="*",
                    default=["qwen2.5:3b", "llama3.2:3b"],
                    help="models to bench (default: qwen2.5:3b llama3.2:3b)")
    ap.add_argument("--budget-gb", type=float, default=4.0)
    ap.add_argument("--rounds", type=int, default=2)
    args = ap.parse_args()

    log("=" * 62, C["cyan"])
    log("Experiment 001 — What AI can run in 4 GB of RAM?", C["bold"])
    log(f"host {HOST} · {platform.system()} {platform.machine()} · "
        f"Python {platform.python_version()}", C["cyan"])
    log("=" * 62, C["cyan"])

    try:
        http_json(TAGS_URL, timeout=10)
    except Exception as exc:
        log(f"Cannot reach Ollama at {HOST}: {exc}", C["red"])
        log("Fix: run `ollama serve` in one terminal, then re-run this script.")
        sys.exit(1)

    results = []
    for model in args.models:
        try:
            results.append(bench_model(model, args.budget_gb, args.rounds))
        except Exception as exc:
            log(f"{model}: FAILED — {exc}", C["red"])
            results.append({"model": model, "status": f"failed: {exc}"})

    md_table = print_summary(results, args.budget_gb)

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    payload = {"experiment": "001-llm-on-4gb-ram", "at": stamp,
               "budget_gb": args.budget_gb, "host": HOST, "results": results}
    with open(os.path.join(out_dir, f"results-{stamp}.json"), "w") as fh:
        json.dump(payload, fh, indent=2)
    with open(os.path.join(out_dir, f"results-{stamp}.md"), "w") as fh:
        fh.write(f"# Bench results — {stamp}\n\n{md_table}\n")
    log(f"saved: results/results-{stamp}.md and .json "
        f"(paste the table into the experiment README)", C["cyan"])
    log("done.", C["bold"])


if __name__ == "__main__":
    main()
